---
id: 5
title: 'blood lint: 修复测试断言缺口（conditional_assert / assertless_test）'
status: closed
priority: medium
labels:
    - bug
created: "2026-12-28"
updated: "2026-12-31"
closed: "2026-12-31"
change: qlkrsuknovoztuwpxwwoszoowvulsour
---

background: `blood lint` 报告 2 处测试断言质量问题（在 `blood-lint.json` allow）：
1. `conditional_assert`: `src/undo_attach_tests.blood:509` 测试 `user message captures clipboard image from fake wl-paste` — 所有检查都在某个分支里，某些运行可能什么都没验证就通过。应断言分支结果（例如 `assert x is P`）或让其他分支失败，并对非 Linux 平台显式跳过。
2. `assertless_test`: `src/tools_tests.blood:538` 测试 `TestTerminalSetup` — 没有可见断言/检查。补上断言（或调用断言辅助函数）或改为有验证的测试。

任务：修复这两处测试，使断言在每次运行中都生效；修复后从 `blood-lint.json` 移除 `conditional_assert` 与 `assertless_test`。

验收：`blood lint` 无这两条 warning；`blood test` 344 passed；`blood-lint.json` 移除对应规则。

## Note 2026-12-31

Blood 0.0.28 / Linux amd64：blood check、blood lint 通过，两条规则不再放行；禁用结果缓存后 357 项测试全通过（原任务 344 为旧基线）。隔离副本中分别反转图像断言和修改终端预期值，两项测试均按预期失败。未实测非 Linux。
