---
id: 43
title: 仅为已验证的回环 provider 请求放开 HTTP 限制
status: closed
priority: high
labels:
    - bug
relations:
    blocks:
        - 46
    related-to:
        - 39
created: "2027-01-02"
updated: "2027-01-02"
closed: "2027-01-02"
change: zttxtwlyuuznoqstortmpkzoxnrsrwpv
---

2027-01-02 评审，发布阻断。引入于 54c9112。

`src/main.blood:716` 只要发现任一回环 provider 就为整个 CLI 放开明文 HTTP 和私有 IP，未选用该 provider 也会生效。无代理时，网页工具也共用该客户端（`src/search.blood:529`）。已通过源码核对作用范围，未向内网发起请求。

验收：仅对实际发往已验证回环端点的模型请求放行；其余请求（包括 fetch/search）保持默认限制。用本地桩或模拟传输覆盖正反用例，包括配置了但未选用回环 provider 的场景。
