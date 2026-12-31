---
id: 27
title: 为 -p 提供实时 JSONL 事件输出
status: closed
priority: medium
labels:
    - feature
created: "2026-12-31"
updated: "2026-12-31"
closed: "2026-12-31"
change: puknknqyzownpxlzsrrnkvoxkwouxwun
---

来源：Vein 特性对照。建议排序：第 9 项（P2）。

首版范围：新增显式输出选项，提供文本增量、工具生命周期和用量事件，不改默认 stdout。

验收标准：事件逐行可解析并在运行中输出；默认不包含完整工具参数和结果；不改变 /export .jsonl 的行为。
