---
id: 28
title: 支持 Streamable HTTP MCP
status: closed
priority: medium
labels:
    - feature
created: "2026-12-31"
updated: "2026-12-31"
closed: "2026-12-31"
change: xtxztvtkrsstwszzulswmswptnurzrxo
---

来源：Vein 特性对照。建议排序：第 10 项（P2）。

首版范围：在保留 stdio 的前提下新增 URL、请求头和超时配置；支持 HTTP JSON 和 SSE 应答。

验收标准：验证初始化、工具发现和调用，且不得输出请求头中的凭据；断线后不自动重发可能已执行的工具调用。
