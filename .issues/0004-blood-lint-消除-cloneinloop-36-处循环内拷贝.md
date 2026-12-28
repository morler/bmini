---
id: 4
title: 'blood lint: 消除 clone_in_loop 36 处循环内拷贝'
status: open
priority: medium
labels:
    - feature
created: "2026-12-28"
updated: "2026-12-28"
change: kslwlvyqvukqnrkuyuxkrwrkpwpyztww
---

background: `blood lint` 报告 36 处 `clone_in_loop` warning（在 `blood-lint.json` 中 allow）。循环内拷贝 Config/Vec/str/AppState 等会导致每轮分配，属于性能问题。

按文件：
- src/commands.blood 14：cmd_pick:361,370(2)、cmd_skills:1563,1564,1566,1588,1606,1616、cmd_thinking:807、cmd_undo:1701(2),1704(2)
- src/agent.blood 9：agent_run_body:967(2),1006、agent_stream_step:873,881,886、run_subagent_core:637、compact_with:501,509
- src/commands_tests.blood 9（测试）
- src/auth.blood 1：grok_device_login_with_opener:1263
- src/tty.blood 1：tty_arg_specs:392
- 测试：src/tty_tests.blood:110、src/undo_attach_tests.blood:483

任务：把循环不变量（如 clone 的 cfg/vec）提到循环外，或改用借用/引用；保持行为不变。修复后从 allow 移除该规则。

验收：`blood lint` 无 clone_in_loop warning；`blood check`、`blood test` 344 passed；`blood-lint.json` 移除对应规则。
