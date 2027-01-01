<img src="assets/header.svg" alt="bmini" width="100%">

A small terminal coding agent written in [Blood](https://github.com/anomalyco/blood):
zero garbage collector, compile-time ownership and algebraic effects, one native
binary. It runs shell commands and edits files in your working directory
**without asking for confirmation**; run it in a directory you trust.

bmini is a fork of [mini](https://github.com/arnavprabhu/mini) by Arnav Prabhu,
licensed under MIT (see [LICENSE](LICENSE)). The original authorship and
license are preserved; the `bmini` names below are preferred, while the old
`mini` configuration paths and `MINI_*` variables still work as fallbacks.

## Install

macOS and Linux:

    curl -fsSL https://github.com/morler/bmini/releases/latest/download/install.sh | sh

Windows, in PowerShell:

    irm https://github.com/morler/bmini/releases/latest/download/install.ps1 | iex

The installers put `bmini` in `~/.local/bin` (macOS and Linux) or
`%LOCALAPPDATA%\Programs\bmini` (Windows), add that directory to `PATH` in your
shell's start-up file when it is missing, and print the installed version. Open
a new terminal afterwards.

| variable | default | meaning |
|---|---|---|
| `BMINI_VERSION` | latest release | a tag to install, such as `v0.7.0` |
| `BMINI_INSTALL_DIR` | `~/.local/bin` (macOS, Linux), `%LOCALAPPDATA%\Programs\bmini` (Windows) | where `bmini` goes |
| `BMINI_DOWNLOAD_URL` | `https://github.com/morler/bmini/releases` | where the release files come from |
| `BMINI_NO_MODIFY_PATH` | off | `1` never edits your shell start-up files |
| `BMINI_FROM_SOURCE` | off | `1` clones the repo and builds locally with the Blood compiler |
| `BMINI_REPO_URL` | `https://github.com/morler/bmini.git` | repository URL (or local path) used when `BMINI_FROM_SOURCE=1` |

The legacy `MINI_VERSION`, `MINI_INSTALL_DIR`, `MINI_DOWNLOAD_URL`, `MINI_NO_MODIFY_PATH`, `MINI_FROM_SOURCE` and `MINI_REPO_URL` names still work; a non-empty `BMINI_*` value wins over the matching `MINI_*` one.

To update, run `bmini update` (or `bmini update v0.7.0` for a specific release), or
run the install command again. When opened interactively, `bmini` checks for a
newer release (cached for 6 hours) and prints a one-line notice when one is
available; set `BMINI_NO_UPDATE_CHECK=1` to turn that check off. To uninstall,
delete the `bmini` binary (and `bmini.exe` on Windows) and the line that ends with
`# bmini` from your shell's start-up file.

Build and install from source with [Blood](https://github.com/anomalyco/blood) (`v0.0.30`, Clang 18+ (Apple Clang 17+) on non-Windows AArch64, Clang 16+ elsewhere, LLD on Linux):

    curl -fsSL https://github.com/morler/bmini/releases/latest/download/install.sh | BMINI_FROM_SOURCE=1 sh

Or manually from a local checkout:

    git clone https://github.com/morler/bmini && cd bmini
    blood pkg fetch
    blood build -o ~/.local/bin/bmini

## Windows

Settings and provider keys go in `%USERPROFILE%\.config\bmini\config` (see
Configuration). The legacy `%USERPROFILE%\.config\mini\config` and key file
`%USERPROFILE%\.config\mini\key` are still read for `opencode`. Commands run
through Git Bash when it is installed; otherwise `bmini` uses PowerShell, and
the model is told to write PowerShell in the `bash` tool. Use a terminal with
ANSI support: Windows Terminal, or any console on Windows 10 version 1511 or
later. Note that Blood's Windows compiler target is experimental in `0.x` and
prebuilt releases currently target Linux and macOS; on Windows, build locally
with `$env:BMINI_FROM_SOURCE = '1'`.

## Build & Test

Requires [Blood](https://github.com/anomalyco/blood) (`v0.0.30`), Clang 18+ (Apple Clang 17+) on non-Windows AArch64, Clang 16+ elsewhere,
and LLD (on Linux). Sources and tests live in `src/`. `package.blood` declares
first-party Blood `http`, `regex`, and `tls`
dependencies pinned in `package.lock`.

    blood pkg fetch          # fetch locked dependencies
    blood check              # type, ownership, and effect check
    blood lint               # static lints
    blood test               # run unit and integration tests
    blood build              # build the bmini binary
    strip bmini              # optional (Blood strips release binaries by default)

`blood check` and `blood lint` run in CI and lefthook pre-commit (`blood check && blood test` on pre-push); existing `blood lint` warning rules are allowed in `blood-lint.json`.

## Usage

    bmini                    interactive session
    bmini -p "prompt"        one-shot: run the agent until it finishes, then exit
    bmini --confirm         ask before each non-read-only model tool call
    bmini update [version]   update bmini to the latest (or given) release
    bmini <tool> [args...]   run one tool directly and print its result

On the first run with no key set, `bmini` asks for a provider and a key and saves
them in the config file. Setting `BMINI_API_KEY` or the key file still works.

Flags: `-m <ref>` or `-model <ref>` model, `provider/model` or
`provider/model:level` · `-provider <name>` provider · `-thinking <level>`
thinking level · `-list-models [filter]` list the provider's models and exit ·
`-code` codemode on · `-c` continue the last session of this directory · `-r`
start with the session picker · `-v` show the model's reasoning · `-version`
print the version and exit · `-h` or `-help` print usage and exit. If stdin is not a terminal and `-p` is empty, stdin
is the prompt; `-r` with `-p` or piped input is an error (exit status 2).

For one-shot runs, add `--jsonl` to stream JSON lines on stdout. Events are
`text_delta` (`delta`), `tool_start` and `tool_end` (`id` and `name`), and `usage`
(`input`, `cached`, `output` and `steps` describe the main loop and keep
their existing meanings). The same `usage` event includes `first_input`
(null if the first main response did not report input), `elapsed_ms`, and
`main`, `subagent`, `summary`, and `total` breakdowns. Each breakdown reports
input, cached and output tokens, model HTTP attempts (including retries), and
how many requests reported input or cache usage (`input_reported`, `cache_reported`).
`known_uncached_input` counts only the uncached part of inputs with a known cache
count. A missing cache count is not a cache miss; compare coverage before
comparing costs. Tool arguments, tool results, and model reasoning are not
included. Diagnostics still go to stderr. This does not change session exports.

## Configuration

A setting comes from the environment first, then from `~/.config/bmini/config`
(`NAME=value` lines at the top; blank lines and `#` comments are ignored), then
the default. The legacy `~/.config/mini/config` is still read when no
`~/.config/bmini/config` exists. Provider sections follow the top settings:

    BMINI_PROVIDER=opencode
    BMINI_MODEL=deepseek-v4.1-flash
    BMINI_EFFORT=high

    [openrouter]
    key=<your-key>
    model=<model-id>

    [local]
    url=http://127.0.0.1:8000/v1
    key=<optional-key>
    model=<model-id>

A `[provider]` section has `url`, `key` and `model`. Built-in providers are
below; any other section with a `url` is a custom OpenAI-compatible provider.

Named `[profile.<name>]` sections define model routes for the `agent` tool:

    [profile.reviewer]
    provider=openrouter
    model=<review-model-id>
    effort=high
    use_for=Read-only code review

Profile names use lowercase letters, digits, `-` and `_`. Only `provider`,
`model`, `effort` and `use_for` are accepted; an unknown field rejects that
profile before a request. `provider` is required. `model` falls back to the
provider section's model and then the provider default; an empty `effort`
inherits the main agent's effort and is clamped to cached model levels when
available. `use_for` is optional and appears in the agent tool description.
Base URLs and credentials still come from the selected provider; in particular,
`key` and `url` belong in the provider section, not the profile. Pass
`profile: "reviewer"` to route that subagent without changing the main agent's
configuration.

`/login` signs in via OAuth (storing tokens in `~/.config/bmini/auth.json`) or
saves an API key into the config file; `/logout` removes the stored credentials.
The legacy `~/.config/mini/auth.json` is still read when no new file exists.

| provider | name | base URL | auth |
|---|---|---|---|
| `opencode` | OpenCode Go | `https://opencode.ai/inference/go/openai/v1` | `BMINI_API_KEY`, `[opencode] key`, `OPENCODE_API_KEY`, or `~/.config/bmini/key` |
| `clinepass` | ClinePass | `https://api.cline.bot/api/v1` | `[clinepass] key`, `CLINE_API_KEY`, `CLINEPASS_API_KEY`, or Cline CLI login in `~/.cline/data/settings/providers.json` |
| `codex` | ChatGPT Sub | `https://chatgpt.com/backend-api/codex` | ChatGPT OAuth (`/login codex`) or `~/.codex/auth.json` |
| `supergrok` | SuperGrok | `https://cli-chat-proxy.grok.com/v1` | xAI OAuth device flow (`/login supergrok`) or `~/.grok/auth.json` |
| `openrouter` | OpenRouter | `https://openrouter.ai/api/v1` | `[openrouter] key` or `OPENROUTER_API_KEY` |
| custom `[name]` | Custom Provider | your Base URL (OpenAI format only) | its `key` (optional) |

For `opencode` the key comes from `BMINI_API_KEY` (falling back to `MINI_API_KEY`), then `[opencode] key`, then `OPENCODE_API_KEY`, then a top-level `BMINI_API_KEY` (falling back to `MINI_API_KEY`), then `~/.config/bmini/key` (falling back to the legacy `~/.config/mini/key`).
API-key providers (`clinepass`, `openrouter`) use their section `key` or their
own environment variable above. ClinePass can also reuse an existing Cline CLI
OAuth login from `~/.cline/data/settings/providers.json` (preferring the
newest `cline-pass` or `cline` auth entry); refreshed WorkOS tokens are sent
with their `workos:` prefix, while plain API keys are sent unchanged.
Subscription providers (`codex`, `supergrok`) use OAuth tokens stored in
`~/.config/bmini/auth.json` (mode `0600`) with automatic token refresh, and can
also reuse existing `~/.codex/auth.json` or `~/.grok/auth.json` logins.
`BMINI_API_KEY` (falling back to `MINI_API_KEY`) is only ever used for
`opencode` and for a server configured with `BMINI_BASE_URL` (falling back to
`MINI_BASE_URL`).

| variable | default | meaning |
|---|---|---|
| `BMINI_PROVIDER` | `opencode` | provider name |
| `BMINI_BASE_URL` | provider URL | OpenAI-compatible base URL |
| `BMINI_MODEL` | provider model | model id |
| `BMINI_API_KEY` | `opencode` key file | key for `opencode` or a `BMINI_BASE_URL` server |
| `BMINI_EFFORT` | `high` | thinking level; `off` (or `none`) sends no thinking setting |
| `BMINI_CODE` | off | `1` turns codemode on |
| `BMINI_THINK` | off | `1` shows the model's reasoning |
| `BMINI_STEPS` | `200` | maximum model responses in one run |
| `BMINI_CONTEXT` | `200000` | context size above which the history is compacted |

For the settings in this table, `MINI_*` names still work in the environment
and config file. A non-empty `BMINI_*` wins over the matching `MINI_*` in the
same source. The environment takes precedence over the file.

The same alias rule applies to the environment-only switches `BMINI_TRUST` and
`BMINI_NO_UPDATE_CHECK` and to the client version overrides
`BMINI_CODEX_VERSION` and `BMINI_GROK_VERSION`.

Use `/login` to save a provider key, `/model [ref]` to choose a model (`model`,
`provider/model`, each with optional `:level`) and `/thinking [level]` (alias
`/effort`) to set the thinking level. Without an argument they open a picker.
The flags `-m`/`-model`, `-provider`, `-thinking` and `-list-models` use the same
provider/model references. On a provider whose model ids contain a slash, write
the full reference, for example `/model openrouter/deepseek/deepseek-chat`.
Command-line flags apply to this run only; `/reload` re-reads the config file
and drops those flag overrides.

## Tools

| tool | params (`*` required) | behaviour |
|---|---|---|
| `bash` | `command*`, `[timeout]` | run `bash -c command` in its own process group |
| `read` | `path*`, `[offset]`, `[limit]` | numbered lines of a file, or a directory listing |
| `write` | `path*`, `content*` | write a file, creating parent directories |
| `edit` | `path*`, `old*`, `new*`, `[all]` | exact string replacement, tolerant of trailing spaces |
| `grep` | `pattern*`, `[path]`, `[glob]`, `[ignore_case]` | search file contents with regex (uses `bgrep` by blood-lang.org, then `rg`, then pure Blood `regex`) |
| `glob` | `pattern*`, `[path]` | find files matching a glob pattern (uses `bgrep`, then `rg`, then pure Blood) |
| `search` | `query*` | web search (DuckDuckGo) |
| `fetch` | `url*` | fetch a URL as readable text |
| `agent` | `prompt*`, `[read_only]`, `[independent]`, `[profile]` | run an isolated single-turn subagent and return its final answer |
| `code` | `script*`, `[timeout]` | run a bash script (codemode) |

Start an interactive session with `--confirm` to require one-time approval for
model calls to `bash`, `write`, `edit`, `code`, `agent`, and all MCP tools.
Type the displayed code and press Enter to approve only the shown call, press
Enter without the code to deny, or press Ctrl-C or Esc to cancel the turn.
Read-only tools do not prompt. Sequential subagents still need approval for
non-read-only calls they propose. An approved `code` or `bash` call authorizes
its entire script, not just the first command. This is not a sandbox: direct
user commands are unchanged, as is the existing MCP startup behavior.
Confirmation requires a terminal (not `-p`, piped input, or `--jsonl`),
disables parallel subagents, and never expands `/goal` permissions.

A batch of two or more `agent` calls can run up to three subagents at once
when every call sets both `read_only: true` and `independent: true`. Only
mark tasks independent if none needs another task’s result. Results are
returned in call order. Mixed batches, writable subagents, and providers
that can refresh OAuth credentials (including ClinePass) stay serial. Profile
eligibility is checked against each call's resolved provider. Different profiles
can therefore compare multiple read-only independent reports in one batch;
reports are labelled with their profile and returned to the main model for
synthesis. bmini does not vote, arbitrate, mix assistant streams, or run parallel
writers.

The built-in `search` and `fetch` tools use `http_proxy`/`HTTP_PROXY` or
`https_proxy`/`HTTPS_PROXY` for the matching URL scheme, falling back to
`all_proxy`/`ALL_PROXY`. Lowercase settings take precedence. With a proxy
configured, these tools require `curl` on PATH and honor `no_proxy`/`NO_PROXY`
(domain suffixes, `*`, and IP ranges in CIDR notation). HTTPS uses CONNECT
through HTTP proxies and verifies certificates. Configure only a trusted proxy:
bmini rejects non-public IP literals and localhost, but the proxy resolves
hostnames and enforces its own network policy. Requests without a
proxy or bypassed by `NO_PROXY` keep using the built-in HTTP client. This
does not change model or update requests.

Additional tools can be loaded from stdio or Streamable HTTP MCP servers configured in
`~/.config/bmini/mcp.json` (falling back to the legacy `~/.config/mini/mcp.json`)
or (for trusted folders) `.bmini/mcp.json` or the legacy `.mini/mcp.json`:

    {
      "mcpServers": {
        "local": { "command": "npx", "args": ["-y", "server-pkg"], "env": {} },
        "remote": {
          "url": "https://mcp.example.com/mcp",
          "headers": { "Authorization": "Bearer YOUR_TOKEN" },
          "timeoutMs": 30000
        }
      }
    }

A remote entry uses `url` instead of `command`, and the endpoint must use HTTPS
with a public address. `headers` and `timeoutMs` are optional; the timeout
applies per request (default 10 seconds for setup and discovery, 60 seconds
for tool calls). The client accepts JSON and SSE responses to POST requests.
It does not follow redirects or replay tool calls after a disconnect. If a
request returns HTTP 404 with a session ID, the session is marked expired and
the next explicit tool call starts a new session before sending its request.
Invalid entries in `mcp.json` are skipped with a warning so other entries
still load. Stdio entries ignore `headers` and `timeoutMs`. Keep any config
file containing credentials private.

In prompts, `@path` attaches files, directories or images (PNG, JPEG, GIF, WebP)
directly to your message, `@clipboard` attaches a clipboard screenshot, and Tab
completes `@path`. Prompt caching hints (`cache_control`) are sent automatically
for Anthropic Claude models and Gemini on OpenRouter.

## Codemode

With `-code` (or `BMINI_CODE=1`) the model is offered only `code`, which runs a
bash script. Every bmini tool is a command inside scripts (the shell PATH starts
with the directory of the `bmini` binary), so a script can chain, loop and filter.

## Display

Answer text (and thinking when enabled) is rendered as streaming Markdown on a
terminal—headings, bold, italic, strikethrough, inline code, fenced code blocks,
links, blockquotes, horizontal rules, task lists, bullets, numbered lists and
aligned box-drawn tables—and written unchanged when piped; long lines are wrapped at word
boundaries, and the continuation lines of a bullet, numbered item or blockquote
line up under its text. Thinking is hidden unless you turn it on (`-v`,
`BMINI_THINK=1`, `/reasoning on`, `/show-thinking on`, or `/settings`). While the
model works, a spinner status line shows what it is doing; text typed during a
run is shown at its end and becomes the start of the next prompt, and Backspace
corrects it. Tool calls get a header with their arguments and a short preview of
the result. In the header, a path inside the
working directory is shown relative to it (`lib/tags.py`), a path elsewhere
under your home starts with `~/`, and a leading `cd <working directory> && ` of
a `bash` or `code` script is left out. The preview of an `edit` is a line diff:
only the changed lines, removed ones in red with `-`, added ones in green with
`+`, and one line of dim context around them. The footer shows main-loop steps,
combined tokens (including subagents and automatic summaries), cached tokens,
main context usage (`ctx XX%`, warning near auto-compact), and time.

## Keys (interactive editor)

Enter submits · Alt+Enter inserts a newline · Backspace deletes the character
before the cursor · Ctrl-W deletes the word before it · Ctrl-U clears the line ·
Ctrl-K deletes to the end of the line · Ctrl-A / Ctrl-E jump to start / end ·
Ctrl-L clears the screen · Left/Right move the cursor · Up/Down move between
lines and then recall history · Alt-B / Alt-F and Ctrl-Left / Ctrl-Right move
by word · Home / End jump to start / end · Tab completes a `/command`, its
argument and file paths, listing the candidates when there are several · paste
is bracketed and keeps its newlines. Typing `/` opens the command menu. In a
picker, typing filters, Up/Down move, Enter selects and Esc cancels. Ctrl-C
clears the line and quits when empty; while a turn runs, Ctrl-C or Esc
interrupts it. During a normal model turn, Enter sends typed text with the
next model request, or starts a new turn if there is no next request. Ctrl-S
queues it for after the current turn. Alt+Enter still inserts a newline.
Queued text is sent as a prompt, not run as a slash or shell command. Unsent
text returns to the editor when the turn is cancelled. Ctrl-D quits on
an empty line. Submitted lines are kept in `~/.local/share/bmini/history` (the
last 1000) across sessions; the legacy `~/.local/share/mini/history` is still read. `/hotkeys` prints this key list.

## Commands

| command | behaviour |
|---|---|
| `/model [ref]` | choose a model from a picker or set `model`, `provider/model` or `provider/model:level` |
| `/thinking [level]`, `/effort [level]` | choose or set the thinking level |
| `/login [provider]` | pick a provider to sign in (OAuth or API key), or add a custom OpenAI-compatible provider |
| `/logout [provider]` | remove a provider's stored key or OAuth token; external key/auth files are never deleted |
| `/settings` | change model, thinking level, provider login, codemode and show thinking |
| `/skills [name\|list\|trust\|clear]` | pick, activate or manage skills from `.bmini/skills`, `.mini/skills` and `.agents/skills` |
| `/new`, `/clear` | start a new session; the old session file stays on disk |
| `/resume` | load a saved session from this directory |
| `/name [name]` | show or set the current session name |
| `/session`, `/status` | show settings, session id, name, file path, usage and totals |
| `/fork` | fork before an earlier typed message and put its text in the next prompt |
| `/clone` | copy the session to a new id and print it |
| `/compact [instructions]` | summarize the history now, keeping what the instructions ask for |
| `/goal <goal>` | work through a goal without typing “continue” after each response |
| `/undo` | revert file edits made in the last turn |
| `/copy` | copy the last answer to the clipboard |
| `/export [path]` | write the session as Markdown, or JSON lines when the path ends in `.jsonl` |
| `/reload` | re-read the config file and rebuild the system prompt |
| `/hotkeys` | print the editor's keys |
| `/code` | toggle codemode |
| `/reasoning [on\|off]`, `/show-thinking [on\|off]` | enable, disable or toggle showing model thinking (saved to config) |
| `/help` | list commands and their notes |
| `/quit`, `/exit` | quit bmini |

While `/goal` runs, press Ctrl-C or Esc to stop it. Cancellation takes effect at
the next checkpoint; an in-flight I/O operation may need to return first.
Goal mode uses only local read, grep, and glob. Requests for other tools stop
the run instead of granting permission.
It also stops when the model reports completion, asks for input, cannot make
progress, or reaches the lower of 12 model steps and `BMINI_STEPS`. Each round
reports progress and what remains. Use a normal prompt if you want to explicitly
request work outside goal mode.

A line starting with `!` runs the rest as a shell command, shows its output and
adds it to the conversation, without calling the model.

To add a prompt template, save a Markdown file such as `review.md` in
`~/.bmini/prompts` or `~/.config/bmini/prompts`, then enter `/review src/main.blood`.
Trusted projects can use `.bmini/prompts`. `$1` through `$9` refer to individual
whitespace-separated arguments, and `$@` inserts them all. Expansion produces a
model prompt, not a shell or slash command. Built-in commands always win.

## Sessions and instruction files

Sessions are stored as one JSON file per session in
`~/.local/share/bmini/sessions/<directory hash>/`, one directory per working
directory. Sessions already under `~/.local/share/mini/sessions/` (and the old
single-file session `~/.local/share/mini/<hash of cwd>.json`) are still listed
as legacy sessions; `bmini` never deletes or moves old session files. `-c`
continues the newest session of this directory; `-r` starts with the `/resume`
picker (cancelling it starts empty).
`/resume` loads a saved session, `/name` names the current one, `/fork` starts
a new session before an earlier message, `/clone` copies the current session to
a new id, and `/export` writes it to a file. The history is saved after every
model turn, after `/compact` and after every `!` line; an empty history is not
written. `/new` starts a fresh session and leaves the old file on disk. When
the context grows past `BMINI_CONTEXT`, or on `/compact`, older messages are
replaced by a summary when there is enough history to compact. Recent messages
are kept verbatim, and tool calls stay with their results.

The system prompt includes `~/.config/bmini/AGENTS.md` (falling back to the legacy
`~/.config/mini/AGENTS.md`) and, from the git root down to the working
directory, each directory's `AGENTS.md` (or `CLAUDE.md` when there is no
`AGENTS.md`), along with available Agent Skills (`SKILL.md` or `<name>.md`) from
`~/.agents/skills`, `~/.bmini/skills`, `~/.mini/skills`, `~/.config/bmini/skills`
and `~/.config/mini/skills`, and—once you trust the folder—project
`.agents/skills`, `.bmini/skills` and `.mini/skills`. When opened interactively in
a never-seen-before directory, `bmini` asks whether you trust the folder (saved
in `~/.config/bmini/trusted.json`, mode `0600`; the legacy
`~/.config/mini/trusted.json` is still read) before loading project instructions
or project skills. Set `BMINI_TRUST=1` (falling back to `MINI_TRUST=1`) to trust
non-interactive runs automatically.

## Releases

Pushing a tag that starts with `v` (for example `v0.7.0`) triggers
`.github/workflows/release.yml`: it runs `blood check`, `blood test`, and
`blood build` on Linux (x86-64, arm64) and macOS (Apple Silicon), then publishes
a GitHub release with `bmini-darwin-arm64`, `bmini-linux-arm64`,
`bmini-linux-amd64`, `checksums.txt`, `install.sh`, and `install.ps1`.

## License

MIT. See [LICENSE](LICENSE).
