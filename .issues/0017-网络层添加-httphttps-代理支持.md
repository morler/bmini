---
id: 17
title: 网络层添加 HTTP/HTTPS 代理支持
status: closed
priority: high
labels:
    - feature
created: "2026-12-31"
updated: "2026-12-31"
closed: "2026-12-31"
change: xrpsnkzlkqwzoxkkvulllnpkwxtkyunl
---

背景：bmini 内置搜索（src/search.blood:536 tool_search，请求 https://html.duckduckgo.com/html/）与抓取（tool_fetch）均通过 src/search.blood:466 http_open_once 使用 http.Client.open 直连。该客户端不支持代理，也不读取 HTTPS_PROXY / HTTP_PROXY / ALL_PROXY / NO_PROXY，导致在仅有代理出口（如当前环境的 127.0.0.1:10808）或纯 IPv6 环境中请求失败：实测 ./bmini search "test" 约 10 秒后报 RequestError.Connect { detail: [2a03:2880:...]:443: Network is unreachable }（IPv4 超时、IPv6 无路由，且底层仅回报最后一个失败地址）。

目标：为网络层添加代理支持，使内置搜索与抓取能复用系统代理环境变量。

实现要点：
- 在 http_open_once（或统一的网络出口封装）按标准规则解析 HTTPS_PROXY / HTTP_PROXY / ALL_PROXY 与 NO_PROXY（区分 http/https 目标、大小写、CIDR/域名后缀等常见形式）。
- HTTPS 代理采用 CONNECT host:port 隧道，再在隧道连接上完成 TLS；确保超时、响应体大小上限、重定向跟随（http_get_bytes）和 User-Agent 保持不变。
- 认证型代理（Proxy-Authorization）按需支持；不泄露凭据到日志或错误信息。
- 无代理配置时保持现有直连行为与失败语义。

验收：设置 HTTP(S)_PROXY 后 ./bmini search 与 ./bmini fetch 能经代理完成请求（用本地模拟代理或可复现端点验证 CONNECT 隧道、NO_PROXY 旁路、超时与错误路径）； unset 代理时原有直连行为不回归；补充相应单元测试；blood check / blood lint / blood test 通过。

附注：即使代理连通，DuckDuckGo HTML 端点对无浏览器指纹的客户端会返回 HTTP 202 挑战页（no results (HTTP 202)），属于搜索后端问题，可与本 issue 分开处理。
