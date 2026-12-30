---
id: 10
title: 统一 bmini 默认命名并兼容 mini 配置与数据
status: closed
priority: high
labels:
    - bug
created: "2026-12-30"
updated: "2026-12-30"
closed: "2026-12-30"
change: qvvumkxtqznrzpvmqlwtkxpzwroqlyou
---

默认构建输出应为 bmini；配置、凭据、数据与项目集成使用 bmini 默认并兼容旧路径和 MINI_*。统一对外品牌、安装脚本和文档；不删除或搬移用户数据。

## Note 2026-12-30

已验证 Blood 0.0.27 check/lint、357 项测试、隔离目录默认构建、配置兼容与 Linux tmux 回归、Linux 安装前缀优先级和旧 PATH 标记迁移；独立安全与数据完整性复核无阻断。未运行 Windows/PowerShell 和真实第三方服务。
