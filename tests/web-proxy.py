#!/usr/bin/env python3
"""Loopback integration test: python3 tests/web-proxy.py ./bmini."""
import base64
from contextlib import ExitStack, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import select
import shlex
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=b"", **headers):
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        for key, value in headers.items():
            self.send_header(key.replace("_", "-"), value)
        self.end_headers()
        self.wfile.write(body)


class Origin(Handler):
    def do_POST(self):
        self.server.posts.append(self.path)
        self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/redirect/chat/completions":
            self.reply(307, Location="/unexpected")
        else:
            chunk = json.dumps({"choices": [{"delta": {"content": "Local model reply"}}]})
            self.reply(200, f"data: {chunk}\n\ndata: [DONE]\n\n".encode(), Content_Type="text/event-stream")

    def do_GET(self):
        if self.path == "/v1/models":
            self.reply(200, b'{"data":[{"id":"fixture-model"}]}', Content_Type="application/json")
        elif self.path == "/redirect":
            self.reply(302, Location="/final")
        elif self.path.startswith("/html/?q="):
            self.reply(200, b'<a class="result__a" href="https://example.test/">Local search result</a>'
                       b'<a class="result__snippet">Served through CONNECT.</a>', Content_Type="text/html")
        else:
            self.reply(200, b"origin reply", Content_Type="text/plain")


class Proxy(Handler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        self.server.seen.append((self.path, self.headers.get("Proxy-Authorization")))
        assert self.headers["User-Agent"].startswith("bmini/")
        if self.path.endswith("/large"):
            self.reply(200, b"x" * 2_300_000)
        elif self.path.endswith("/chunked"):
            self.send_response(200)
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            self.wfile.write(b"3\r\nabc\r\n2\r\nde\r\n0\r\n\r\n")
        else:
            self.reply(200, b"proxy reply", Content_Type="text/plain")

    def do_CONNECT(self):
        auth = self.headers.get("Proxy-Authorization")
        self.server.seen.append((self.path, auth))
        if self.path == "html.duckduckgo.com:443" and self.server.stall_search:
            self.connection.settimeout(30)
            self.connection.recv(1)
            return
        if self.path == "html.duckduckgo.com:443":
            # The test certificate also covers this name; never contact the external site.
            auth = self.server.auth
        elif self.path != self.server.target:
            self.reply(502)
            return
        if auth != self.server.auth:
            self.reply(407, Proxy_Authenticate='Basic realm="test"')
            return
        with socket.create_connection(("127.0.0.1", self.server.tls_port), timeout=2) as upstream:
            self.send_response(200, "Connection established")
            self.end_headers()
            peers = {self.connection: upstream, upstream: self.connection}
            while ready := select.select(list(peers), [], [], 3)[0]:
                for src in ready:
                    try:
                        data = src.recv(65536)
                        if not data:
                            return
                        peers[src].sendall(data)
                    except OSError:
                        return


class TestServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            super().handle_error(request, client_address)


@contextmanager
def server(handler, tls=None):
    with TestServer(("127.0.0.1", 0), handler) as srv:
        if tls:
            srv.socket = tls.wrap_socket(srv.socket, server_side=True)
        worker = threading.Thread(target=srv.serve_forever, daemon=True)
        worker.start()
        try:
            yield srv
        finally:
            srv.shutdown()
            worker.join()


def main(binary, tmp, stack):
    cert, key = tmp / "cert.pem", tmp / "key.pem"
    config = tmp / "openssl.cnf"
    config.write_text("[req]\ndistinguished_name=dn\nx509_extensions=ext\n[dn]\n[ext]\nsubjectAltName=DNS:proxy-test.example,DNS:html.duckduckgo.com\n")
    subprocess.run([
        "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=proxy-test.example", "-config", str(config), "-out", str(cert), "-keyout", str(key),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    secure = stack.enter_context(server(Origin, tls))
    proxy = stack.enter_context(server(Proxy))
    proxy.seen = []
    proxy.stall_search = False
    proxy.tls_port = secure.server_port
    proxy.target = f"proxy-test.example:{secure.server_port}"
    proxy.auth = "Basic " + base64.b64encode(b"test:proxy-secret").decode()
    proxy_url = f"http://127.0.0.1:{proxy.server_port}"
    auth_proxy = proxy_url.replace("://", "://test:proxy-secret@")
    origin_url = "http://127.0.0.1"
    public_url = "http://proxy-test.example"
    secure_url = "https://" + proxy.target

    # A user's curlrc must not disable TLS validation or redirect output.
    (tmp / ".curlrc").write_text("insecure\n")

    # A test-only curl executable supplies the fixture CA without changing system trust.
    curl = shutil.which("curl")
    assert curl is not None
    trusted_bin = tmp / "bin"
    trusted_bin.mkdir()
    wrapper = trusted_bin / "curl"
    wrapper.write_text(f'#!/bin/sh\nexec {shlex.quote(curl)} --disable --cacert {shlex.quote(str(cert))} "$@"\n')
    wrapper.chmod(0o700)
    trusted_path = str(trusted_bin) + os.pathsep + os.environ["PATH"]

    def run(tool, *args, **overrides):
        env = {"PATH": os.environ["PATH"], "HOME": str(tmp), "BMINI_NO_UPDATE_CHECK": "1"}
        proc = subprocess.run([binary, tool, *args], env=env | overrides, cwd=tmp,
                              capture_output=True, timeout=35)
        wire = proc.stdout + proc.stderr
        assert b"proxy-secret" not in wire and proxy.auth.encode() not in wire
        return (wire if tool.startswith("-") else proc.stdout).strip()

    assert b"RequestError.Insecure" in run("fetch", origin_url)

    plain = stack.enter_context(server(Origin))
    plain.posts = []
    model_url = f"{origin_url}:{plain.server_port}"
    bmini_config = tmp / ".config" / "bmini" / "config"
    bmini_config.parent.mkdir(parents=True, exist_ok=True)
    bmini_config.write_text(
        f"BMINI_PROVIDER=remote\n[remote]\nurl={public_url}/v1\nkey=test\nmodel=stub\n"
        f"[local]\nurl={model_url}/v1\nkey=test\nmodel=stub\n"
        f"[redirect]\nurl={model_url}/redirect\nkey=test\nmodel=stub\n"
    )
    assert b"RequestError.Insecure" in run("fetch", model_url)
    assert b"RequestError.Insecure" in run("fetch", model_url, BMINI_PROVIDER="local")
    assert b"fixture-model" in run("-provider", "local", "-list-models")
    assert b"Local model reply" in run("-p", "hello", BMINI_PROVIDER="local", HTTP_PROXY=proxy_url)
    assert b"Local model reply" in run("-p", "hello", BMINI_BASE_URL=model_url + "/v1")
    assert b"HTTP 307" in run("-p", "hello", BMINI_PROVIDER="redirect")
    assert b"http is not allowed" in run("-p", "hello")
    assert plain.posts == ["/v1/chat/completions"] * 2 + ["/redirect/chat/completions"]
    assert run("fetch", public_url, HTTP_PROXY=proxy_url) == b"proxy reply"
    assert proxy.seen[-1][0] == public_url + "/"
    assert run("fetch", public_url, http_proxy=proxy_url, HTTP_PROXY="http://127.0.0.1:1") == b"proxy reply"
    assert run("fetch", public_url, ALL_PROXY=proxy_url) == b"proxy reply"
    assert b"not a public address" in run("fetch", origin_url, HTTP_PROXY=proxy_url)
    before = len(proxy.seen)
    for bypass in ["127.0.0.1", "127.0.0.0/8", "*"]:
        assert b"RequestError.Insecure" in run("fetch", origin_url, HTTP_PROXY=proxy_url, NO_PROXY=bypass)
    assert len(proxy.seen) == before
    assert b"RequestError.Insecure" in run("fetch", origin_url, HTTP_PROXY=proxy_url, REQUEST_METHOD="GET")
    assert len(run("fetch", public_url + "/large", HTTP_PROXY=proxy_url)) == 2_097_152

    assert run("fetch", public_url + "/chunked", HTTP_PROXY=proxy_url) == b"abcde"
    assert run("fetch", secure_url, HTTPS_PROXY=proxy_url, PATH=trusted_path).startswith(b"error:")
    assert proxy.seen[-1] == (proxy.target, None)
    for ca in ["CURL_CA_BUNDLE", "SSL_CERT_FILE"]:
        assert run("fetch", secure_url, HTTPS_PROXY=auth_proxy, **{ca: str(cert)}).startswith(b"error:")
    assert proxy.seen[-1] == (proxy.target, proxy.auth)
    assert run("fetch", secure_url + "/redirect", HTTPS_PROXY=auth_proxy,
               PATH=trusted_path) == b"origin reply"
    assert proxy.seen[-2:] == [(proxy.target, proxy.auth)] * 2
    assert b"Local search result" in run("search", "proxy test", HTTPS_PROXY=proxy_url,
                                         PATH=trusted_path)
    assert proxy.seen[-1] == ("html.duckduckgo.com:443", None)
    if "--timeout" in sys.argv[2:]:
        proxy.stall_search = True
        started = time.monotonic()
        assert b"proxy request timed out" in run("search", "proxy stall", HTTPS_PROXY=proxy_url)
        assert time.monotonic() - started < 25


if __name__ == "__main__":
    with ExitStack() as stack:
        tmp = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        main(str(Path(sys.argv[1]).resolve()), tmp, stack)
    print("bmini web proxy checks passed")
