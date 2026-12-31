---
id: 13
title: 固定 CI 和发布流程的 Blood 安装器版本
status: open
priority: medium
labels:
    - bug
created: "2026-12-31"
updated: "2026-12-31"
change: uktklmyprluoxoszsznvzqmnopsvqnkx
---

来源：2026-12-31 提交评审，c3ea8aa。.github/workflows/ci.yml:33、:65 和 .github/workflows/release.yml:40 固定了 Blood 0.0.28，但下载的是上游 raw/HEAD 安装器，同一项目提交仍可能随上游脚本变化而构建失败。

验收：三处使用与 Blood 0.0.28 对应的固定安装器引用；确认该引用包含安装脚本且支持 --version 0.0.28；工作流静态检查通过，并在可用的 CI runner 验证安装。
