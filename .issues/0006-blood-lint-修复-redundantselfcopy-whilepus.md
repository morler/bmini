---
id: 6
title: 'blood lint: 修复 redundant_self_copy / while_push_grow 并清理 needless_clone'
status: closed
priority: low
labels:
    - feature
created: "2026-12-28"
updated: "2026-12-31"
closed: "2026-12-31"
change: vrrounqqsosukyytoqvonupqkwrlppyv
---

background: `blood lint` warning/advice 中的性能与可自动修复项：
- `redundant_self_copy` (warning, 唯一可自动修复项): `src/agent.blood:862` `ui: app.ui.clone()` — UiState 使用时会自行拷贝，移除 `.clone()`。
- `while_push_grow` (advice, 2 处): `src/api.blood:203` chat_sse_process_line 的 `st.result.calls` 与 `src/md.blood:530` render_table 的 `aligns` — 循环内逐 push 增长未预留，建议 push 前 reserve。
- `needless_clone` (advice, 316 处): 向只读借用参数传了不需要的 clone（分布 src/auth_tests、src/agent、src/commands、src/tty 等，可用 `blood lint --format=compact` 查看）。可以分批用 `blood lint --fix` 或手工清理，注意仅 advice，不改行为。

任务：先修 `redundant_self_copy`（可 `blood lint --fix` 或手动），处理 while_push_grow，再分批清理 needless_clone。
验收：`blood lint` 无 redundant_self_copy / while_push_grow；needless_clone 数量按批下降；`blood test` 344 passed；从 `blood-lint.json` 移除 `redundant_self_copy`。

## Note 2026-12-31

Blood 0.0.28 / Linux amd64：移除 redundant_self_copy 放行项；全量 lint 中 redundant_self_copy 1→0、while_push_grow 2→0、needless_clone 310→91。新增稀疏 SSE 索引回归；check、lint、关闭缓存的 358 项测试、构建与 CLI 版本冒烟、TTY 换行和配置兼容通过。其余 needless_clone 未清零。
