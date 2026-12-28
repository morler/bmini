---
id: 4
title: 'blood lint: 消除 clone_in_loop 36 处循环内拷贝'
status: closed
priority: medium
labels:
    - feature
created: "2026-12-28"
updated: "2026-12-28"
closed: "2026-12-28"
change: lwklnzxpswpstppryqtqpqtwoxywuxly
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

## Note 2026-12-28

已消除全部 36 处 clone_in_loop：去掉对 bare borrow 参数的多余 .clone()（agent.blood 的 agent_auth_cfg/offered_tools/stream_chat_with_tools/read_only_batch/agent_stream_step、commands.blood 的 pick_step/pick_frame/is_project_trusted/discover_skills/project_only_skills/skill_is_active_state/trust_project/trust_root/short_path、auth.blood 的 oauth_post_token、tty.blood 的 cmd_slash_args、三个测试文件），cmd_thinking 将 think_normalize(app.cfg.effort) 提到循环外。blood-lint.json 的 allow 移除 clone_in_loop。

验证：blood check ok；BLOOD_NO_VERDICT_CACHE=1 blood test 344 passed；blood lint exit 0 且无 clone_in_loop warning；blood build + -version 通过；lefthook pre-commit --all-files 与 pre-push --force 均通过。
