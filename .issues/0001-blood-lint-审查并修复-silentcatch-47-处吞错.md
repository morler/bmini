---
id: 1
title: 'blood lint: 审查并修复 silent_catch 47 处吞错'
status: closed
priority: high
labels:
    - bug
created: "2026-12-28"
updated: "2026-12-28"
closed: "2026-12-28"
change: ywxksqwultuotxknqqvusrzlmlkqvspy
---

background: `blood lint` 报告 47 处 `silent_catch` warning（当前在 `blood-lint.json` 中被 allow，未阻塞 CI）。catch-all 分支吞掉了失败，既不重新失败也不报告错误，可能掩盖真实故障。

主要位置（按文件）：
- `src/auth.blood` 15 处：oauth_ensure_fresh_with:835、oauth_ensure_token_with:783、oauth_post_token:607、oauth_read_all:112、parse_auth_callback:918、parse_unix_expiry:244、codex_oauth_login_with_opener:1143、codex_oauth_login_with_fallback:1172、grok_device_login_with_opener:1227、jwt_claims:481、parse_json_bytes_opt:186、parse_json_str_opt:195、query_str:900、read_http_request:1004、target_path_query:1043
- `src/agent.blood` 7 处：build_system_prompt:182、context_limit:403、git_branch:133、run_call:764、save_cut:301、step_limit:388、agent_is_file:32
- `src/api.blood` 2 处：list_models:739、api_post_stream_attempt:1482
- `src/commands2.blood:227` status_text、`src/tty.blood:821` tty_preload_models、`src/update.blood:76` update_parse_i64_opt
- 测试文件 22 处：auth_tests 5、mcp_tests 10、agent_tests 2、config_tests 1、tty_tests 1、undo_attach_tests 1

任务：
1. 逐处确认 catch-all 是否合理（如解析可选值返回默认值），尽量改为具体错误模式匹配或显式记录/返回错误；对确实需要忽略的，加注释说明理由。
2. 修复后从 `blood-lint.json` 的 allow 中移除 `silent_catch`，运行 `blood lint`、`blood check`、`blood test` 确认 0 warning（该规则）且 344 tests 通过。

验收：`blood lint` 不再有 silent_catch warning；`blood test` 344 passed；`blood-lint.json` 移除对应规则。

## Note 2026-12-28

已全部修复：27 处生产代码 + 20 处测试的 catch-all 改为具体错误模式（IoError/Malformed/Overflow/json.Bad/NotFound/MiniError 各变体）。blood-lint.json 移除 silent_catch。blood lint exit 0（0 silent_catch warning），blood check 通过，blood test 344 passed。
