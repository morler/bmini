---
id: 38
title: 为 bmini 添加多模型调用机制
status: closed
priority: medium
labels:
    - feature
created: "2027-01-01"
updated: "2027-01-01"
closed: "2027-01-01"
change: uplusonklvpqqutyznurqzxpsqryqvnq
---

参考 ../../go/qit 的 profiles + subagent_profiles。先评估可行性并确认语义：A）主代理与子代理按 profile 路由到不同模型；B）同请求并行调用多个模型并仲裁。当前只调研讨论，不修改代码。已有 src/agent_parallel.blood 可复用并发与取消基础。

## Note 2027-01-01

调研结论：qit 通过 profiles + subagent_profiles 给独立子进程选择 provider/model/effort（docs/configuration.md:21-34、internal/agent/subagent.go:74-107），不是向同一主会话混入多模型输出。bmini 可复用 stream_chat_metered(Config)（src/api.blood:1634-1658）和 run_independent_agents 的限流/取消（src/agent_parallel.blood:52-81）。建议第一阶段只做命名 model profile + agent工具profile参数 + 子代理独立Config，默认只读、保留最多3并发；多个independent调用可返回多模型报告给主模型汇总。暂不做自动投票/仲裁、共享主历史或并发写。待用户确认是否接受该范围。

## Note 2027-01-01

### 可行性与实施方案

**结论：可行，建议分阶段。**优先实现 qit 式的“命名 profile + 子代理级模型路由”，再复用 independent agent 支持多模型只读并行比较；暂不把多个模型的流直接混入主会话，不做自动投票或自动仲裁。

#### 参考实现与现有基础

- qit 通过 `profiles` + `subagent_profiles` 为独立子进程选择 provider/model/effort，子进程通过 `-p <profile>` 或显式 model 参数启动，见 `../../go/qit/docs/configuration.md:21-34`、`../../go/qit/internal/agent/subagent.go:74-107`、`../../go/qit/internal/tools/subagent.go:17-26`。
- bmini 的 `stream_chat_metered` 已接收完整 `Config`，不同子代理使用不同 provider/model 不需要重写 HTTP/SSE 层，见 `src/api.blood:1634-1658`。
- bmini 已有最多 3 个并行、可取消的 independent agent，单个子代理失败会转换为各自结果；但当前所有子代理都克隆同一个 `app.cfg`，见 `src/agent_parallel.blood:26-81`。
- 当前 `agent` 工具只有 `prompt`、`read_only`、`independent` 参数，见 `src/tools.blood:211-218`。

#### 第一阶段建议范围

1. 增加命名 model profile，首版只包含 `provider`、`model`、`effort` 和可选 `use_for`；base URL 与密钥仍从现有 provider 解析，不重复保存密钥，也不复制 qit 的 prompt/MCP/权限 overlay。
2. 给 `agent` 工具增加可选 `profile` 参数，并在工具描述中列出可用 profile 及其用途；未知 profile、缺失认证应在发送请求前报错。
3. 子代理启动时克隆 `AppState` 并替换独立 `cfg`，主代理配置保持不变；profile 不得扩大文件写入或工具权限，普通子代理维持现有 `read_only` 行为。
4. 并行路径按每个调用分别解析 profile，复用现有最多 3 并发、取消和部分失败返回机制。多模型并行比较首版仅用于 `read_only=true` 的 independent agent。
5. 主模型可同时发起多个不同 profile 的只读子代理，收到带 profile 标识的独立报告后自行比较和汇总；子代理用量继续汇总，同时保留可区分 profile 的展示。
6. 补充配置解析、profile 路由、主配置不被修改、并行不同 profile、单个失败、取消和权限不变的测试。

#### 暂不实施

- 同一主历史并行插入多个 assistant 流，避免破坏消息、工具调用和 UI 顺序。
- 自动投票、自动选择获胜答案或额外仲裁模型。
- 并行写文件；如后续需要，必须另行设计路径锁、冲突检测和 undo。
- 直接照搬 qit 的独立子进程及完整 profile 体系。
- 新增 wire protocol；首版只支持 bmini 已有 provider。

#### 风险与边界

- 当前并行前检查使用父代理 provider，多 profile 下必须改为检查每个子代理解析后的 provider，否则 OAuth/clinepass 限制会误判，见 `src/agent_parallel.blood:10-12`。
- 当前用量和会话元数据主要按单一主模型记录，见 `src/types.blood:95-122`、`src/types.blood:150-162`；逐模型计费与持久化统计可后续增强。
- qit 的原生 Anthropic/Gemini 适配器不能直接复用到 bmini，增加协议属于独立工作。

#### 待确认

- A（推荐）：上述子代理 profile 路由，加多个只读 independent 子代理并行比较。
- B：同一个用户请求自动扇出到多个模型，并由系统自动仲裁。

当前仅记录调研与方案，未修改业务代码；实施范围等待确认。

## Note 2027-01-01

用户确认实施 A：命名 model profile + agent profile 路由，支持多个只读 independent 子代理并行比较；不做自动仲裁、主历史混流或并行写。

## Note 2027-01-01

已实施 A：`[profile.<name>]` 配置、agent profile 路由、主配置隔离、effort 缓存夹取、按解析 provider 的只读并行门禁和 profile 报告标识。验证：blood check、blood lint（0 findings）、blood test（427 passed）、blood build、./bmini -version 均通过；独立审查无阻断项，相关重要发现已修复并回归。未接真实 provider 或真实 OAuth 验证。
