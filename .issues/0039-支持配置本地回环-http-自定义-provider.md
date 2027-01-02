---
id: 39
title: 支持配置本地回环 HTTP 自定义 provider
status: closed
priority: medium
labels:
    - feature
created: "2027-01-02"
updated: "2027-01-02"
closed: "2027-01-02"
change: zqoxonlnwvmqxrmumtzoqozymrwwtumm
---

bmini 的 http.Client.Host 默认禁用明文 HTTP 与私有 IP，导致 [basalt] 等本地回环 OpenAI 兼容 provider 无法连接。当配置中存在回环 HTTP provider URL 时，启用允许回环 HTTP 的 Client.Reactor 配置；其余情况保持 fail-closed 默认。
