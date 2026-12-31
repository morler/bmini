---
id: 33
title: 支持仅在终端显示的 !!command
status: closed
priority: low
labels:
    - feature
created: "2026-12-31"
updated: "2026-12-31"
closed: "2026-12-31"
change: puknknqyzownpxlzsrrnkvoxkwouxwun
---

来源：Vein 特性对照。建议排序：附加小改（P3）。

首版范围：新增 !!command，运行方式沿用 !command，但不把命令或结果写入模型会话历史。

验收标准：命令结果仍显示在终端；下一次模型请求和会话导出都不含本次命令及结果；!command 保持现有行为。不宣称沙箱或隐私模式。
