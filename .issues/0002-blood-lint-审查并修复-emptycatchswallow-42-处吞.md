---
id: 2
title: 'blood lint: 审查并修复 empty_catch_swallow 42 处吞错'
status: closed
priority: medium
labels:
    - bug
created: "2026-12-28"
updated: "2026-12-28"
closed: "2026-12-28"
change: urtuvkymwzyswvwrsvoytwslwwulwrtm
---

background: `blood lint` 报告 42 处 `empty_catch_swallow` warning（当前在 `blood-lint.json` 中被 allow）。catch 分支静默吞错并返回 `()` 或 `""`。

主要位置：
- `src/update.blood` 9 处：replace_executable:308,313,323,335,337,340,350；current_exe_path:356,362
- `src/attach.blood` 6 处：capture_command_bytes:190、read_temp_bytes:211、read_clipboard_image:230,238,250,258
- `src/session.blood` 4 处：export_session:1054、hist_append:1231、write_atomic_text_mode:199,209
- `src/skills.blood` 3 处：git_root:47、project_walk_dirs:377、skill_deactivate:482
- `src/config.blood` 2 处：cfg_key_file:177,178；`src/main.blood` 2 处 cli_out:12/cli_err_raw:18；`src/commands.blood` 2 处 cmd_write_out:44/cmd_write_err:50；`src/types.blood` 2 处 write_file_atomic_mode:488,493；`src/tty.blood` 2 处 tty_need_nl:403/tty_write_out:205；`src/ui.blood` 2 处 write_out_text:676/write_err_text:682
- 其余：src/editor.blood:833、src/search.blood:403、src/sys.blood:48、src/tools_tests.blood:530、src/mcp_tests.blood:307(2)、src/session_tests.blood:617、src/tty_tests.blood:72

任务：逐处判断是合理兜底（忽略返回值）还是应传播/记录错误；修复后从 `blood-lint.json` allow 中移除 `empty_catch_swallow` 并验证。

验收：`blood lint` 无 empty_catch_swallow warning；`blood check` 与 `blood test`（344 passed）通过；`blood-lint.json` 移除对应规则。

## Note 2026-12-28

已全部修复：45 处 empty_catch_swallow（issue 原记 42 处，tty_tests.blood:72 一块有 4 臂；config.blood 两臂同默认值合并计 1 处改写）统一改为 `f() ?? 默认值`（search_url 的 NotFound 臂改为 `return ""`）。未新增日志、未改成向上传播。blood-lint.json 移除 empty_catch_swallow。blood lint exit 0（0 warning / 0 empty_catch_swallow），blood check 通过，blood test 344 passed，blood build 通过。
