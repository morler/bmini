---
id: 13
title: 固定 CI 和发布流程的 Blood 安装器版本
status: closed
priority: medium
labels:
    - bug
created: "2026-12-31"
updated: "2026-12-31"
closed: "2026-12-31"
change: xmxvptqvrlupxpzmsxwyuqpzkmttwptm
---

来源：2026-12-31 提交评审，c3ea8aa。.github/workflows/ci.yml:33、:65 和 .github/workflows/release.yml:40 固定了 Blood 0.0.28，但下载的是上游 raw/HEAD 安装器，同一项目提交仍可能随上游脚本变化而构建失败。

验收：三处使用与 Blood 0.0.28 对应的固定安装器引用；确认该引用包含安装脚本且支持 --version 0.0.28；工作流静态检查通过，并在可用的 CI runner 验证安装。

## Note 2026-12-31

固定到 v0.0.28 对应的完整提交；本地 Linux x86_64 从固定 URL 成功安装并确认版本。actionlint 工作流校验通过，完整输出与基线相同（4 条现有 ShellCheck 信息）；未运行远程 CI。
