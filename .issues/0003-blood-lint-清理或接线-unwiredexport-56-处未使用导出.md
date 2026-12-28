---
id: 3
title: 'blood lint: 清理或接线 unwired_export 56 处未使用导出'
status: open
priority: medium
labels:
    - feature
created: "2026-12-28"
updated: "2026-12-28"
change: kslwlvyqvukqnrkuyuxkrwrkpwpyztww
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
