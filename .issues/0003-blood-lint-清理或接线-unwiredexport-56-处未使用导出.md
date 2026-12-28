---
id: 3
title: 'blood lint: 清理或接线 unwired_export 56 处未使用导出'
status: closed
priority: medium
labels:
    - feature
created: "2026-12-28"
updated: "2026-12-28"
closed: "2026-12-28"
change: nssrzqtzyrqwtlqpnoxnwnwvkmppsszy
---

background: `blood lint` 报告 56 处 `unwired_export` warning（在 `blood-lint.json` 中 allow）。这些 public 函数有测试但没有生产代码调用，属于“已构建未接线”。

按文件：
- src/pick.blood 12：pick_match:325、pick_render:418、pick_run:893、pick_one_string:863、pick_ed_slash_word:1171、pick_ed_menu_filter:1184、pick_ed_has_command:1195、pick_ed_slash_arg:1317、pick_ed_arg_cands:1338、pick_ed_arg_lcp:1358、read_secret_bytes:1096、read_secret:1123
- src/ui.blood 9：ansi_bold:19、ansi_yellow:27、DiffKind.symbol:327、ui_wait:629、ui_note:652、status_draw:657、ui_text_raw:720、ui_reason_raw:738、ui_step_end:754
- src/config.blood 6：prov_wire:243、provider_key:402、provider_has_saved_auth:412、load_config:722、model_levels_with:779、select_model:955
- src/auth.blood 3：provider_uses_oauth_key:84、oauth_ensure_fresh_with:810、codex_oauth_login_with_opener:1128
- src/skills.blood 3：is_project_trusted_session:132、find_skill:544、skills_prompt_section_state:593
- src/tty.blood 3：from_text:354、interactive_step:712、compact_and_save:306（另见下）
- src/api.blood 3：parse_stream_sse:271、parse_responses_stream_sse:525、complete_chat:1591
- src/session.blood 3：session_current_id_in:296、session_clip_commands:1084、session_utf16_le:1099
- src/editor.blood 3：ed_complete:581、ed_default_command_names:585、read_line_from_bytes:1315
- src/sys.blood 3：sys_pick_shell:8、sys_output_setup:72、sys_output_restore:74
- 其他：src/types.blood 2（ascii_upper:381、j_f64:228）、src/tools.blood 2（short:68、edit_replace_content:523）、src/agent.blood 1（compact:548）、src/mcp.blood 1（mcp_tool_schema:793）、src/update.blood 1（fetch_latest_version:221）、src/undo.blood 1（undo_record:20）

任务：对每个函数确认是（a）死代码应删除及其测试，还是（b）应接入生产路径，还是（c）有意保留的 API（则考虑调整可见性/加 allow 说明）。分批处理，保持行为不变。

验收：`blood lint` 无 unwired_export warning；`blood check`、`blood test` 344 passed；`blood-lint.json` 可移除对应规则（或若保留部分，需有 issue 注释说明）。

## Note 2026-12-28

处理分类与结果：
- 56 处原报告中的 54 个免费函数：均为测试专用（测试包装或同文件内部调用），生产路径已由对应 `_with/_live/...` 版本承载；改为 `priv fn`，不改变运行时行为。
- `DiffKind.symbol`（src/ui.blood）：生产无调用，diff 预览已内联符号；删除该关联方法，测试辅助改用测试内 `diff_kind_symbol`。
- `TtyInput.from_text`（src/tty.blood）：仅测试使用；删除并在 tty_tests.blood 5 处直接构造 `TtyInput { buf: std.bytes.of_str(...), pos: 0, eof: true, live: false }`。
- 降低可见性后连带暴露 6 处新的 `unwired_export`：
  - `load_config_with`、`think_levels_vec`（src/config.blood）、`pick_one_bytes`（src/pick.blood）、`status_line_text`、`cut_cols`（src/ui.blood）：同样仅测试调用，改为 `priv fn`。
  - `EditorSink.buffer`、`EditorSink.text`（src/editor.blood）：删除关联方法，调用方改用默认构造 `EditorSink {}` 与 `sink.buf.to_str() ?? ""`。
- `blood-lint.json` 已从 `allow` 移除 `"unwired_export"`（其余 4 项保留）。
验证：
- `blood check` ok
- `blood test` 344 passed / 0 failed
- `blood lint` exit 0，0 warning，无 `unwired_export`
- `blood build` 成功，`-version` 输出 bmini v0.7.0 linux/amd64
- `lefthook run pre-commit --all-files` 2 passed；`lefthook run pre-push --force` 1 passed

## Note 2026-12-28

剩余风险复核（外部/跨包依赖）：
- 结论：当前不存在真实外部风险，bmini 是纯二进制包（package.blood: entry mini.main、ffi: Ffi {}、无库导出/FFI/@export）；仓库内 40 个源文件均为 namespace mini，全部消费者为同包源文件或 *_tests.blood。
- 依赖面复核：package.lock 无包依赖 bmini；blood-lang workspace 不包含 bmini；README、AGENTS、CI、release、install 脚本均未将这些符号作为公开 API 或提及。
- 防回归：blood-lint.json 已移除 unwired_export，CI 与 lefthook 均运行 blood lint；blood check / blood lint / blood test 当前全通过（344 passed）。
- 仅在未来把 src/ 拆成独立库包供外部 Dep 引入时，才需按实际外部调用列表重新评估对应符号的 pub 可见性；当前无需动作。
