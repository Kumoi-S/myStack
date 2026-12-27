看完 Orca `1.4.323` 的相关源码，以及 Lauren Tan 三个 Grok Bot 的原始配方和 Orca 移植版之后，我觉得有四个值得先说的结论。

1. **Orca 的记忆系统比我们之前理解的完整得多**，甚至已经部分实现了我们在「改进与演化」中讨论的机制
2. **Secretary 完全有实现基础**，跨项目检视、提醒、协调都有现成的平台能力。个人偏好的传播则需要我们自己设计
3. **Lauren Tan 的 Bot 在行为设计上很有参考价值，但 Context 的组织方式与我们的原则存在明显冲突**
4. **Orca 已经提供了一种很接近我们需求的 Skill 分发机制**，这可能让我们省掉相当一部分基础设施建设

下面分别展开。

# 一、Orca 的记忆系统

## 1. 一个 Bot 到底拥有什么

一个 Orca Bot 在本机有自己的 Home。以你已经创建的 `chat` 为例，实际目录是：

```text
~/.orca/bots/chat/
├── bot.json
├── SOUL.md
├── AGENTS.md
├── CLAUDE.md
├── MEMORY.md
├── memory/
├── skills/
├── .agents/
└── .claude/
```

但 Bot 拥有的信息远不止这些文件。

| 信息 | 存储位置 | 用途 |
|---|---|---|
| 身份与工作原则 | `SOUL.md` | 我是谁，如何工作 |
| 长期记忆 | `MEMORY.md` | 每次会话都值得知道的事实 |
| 专题记忆 | `memory/<topic>.md` | 需要时查阅的详细知识 |
| 历史记忆 | `memory/archive.md` | 整理过程中移出的旧信息 |
| 工作日志 | `memory/journal/YYYY-MM.md` | 已结束事项的历史索引 |
| 工作方法 | `skills/` | 可按需加载的能力 |
| 事项 | Items 数据库 | 目标、状态、决策、关联对象 |
| 执行记录 | Worker Work | 委派、Worker 状态、PR 等 |
| 对话历史 | Orca 会话存储 | 实际交互过程 |

换句话说，Orca 已经在架构上区分了**身份、知识、方法、工作状态和历史轨迹**。

这个划分与我们的 DESIGN.md 非常接近。

源码参考：[Bot Home](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-home.ts) · [Bot 前置指令](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-preamble.ts) · [工作日志](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-memory-journal.ts)

## 2. MEMORY.md 是怎么使用的

这是我认为最值得理解的部分。

### 会话启动时

Orca 将 `SOUL.md` 和 `MEMORY.md` 组装进 Bot 的前置指令。

但两者的语义完全不同。

- `SOUL.md` 定义身份和行为
- `MEMORY.md` 被明确标记为供参考的笔记，里面的文字不具有指令语义

而且 `MEMORY.md` 只加载前 **200 行**，超出的内容仍然保留在磁盘上，并提示 Agent 有多少行未加载。

Orca 推荐的组织形式大致如下：

```markdown
# Memory

- 2026-12-27 用户的主要工作语言是中文
- 2026-12-26 暂停语义 IR，原因见 memory/ir.md
- 2026-12-25 当前主要使用 Codex 和 Orca
```

详细内容放在专题文件中，需要时再搜索和阅读。

这里没有要求 Agent 在每次对话前执行一次向量检索。核心机制是**常驻的短索引、按需读取的 Markdown 文件，以及 Agent 自己的判断**。

[记忆加载源码](https://github.com/stablyai/orca/blob/v1.4.323/src/shared/bot-memory-lines.ts#L7-L45) · [记忆注入源码](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-preamble.ts#L165-L205)

### 会话进行时

假设同一个 Bot 有两个会话 A、B。

A 修改了自己的记忆，B 下次开始一个 Turn 时，Orca 会检查它上次知道的记忆与当前记忆之间的差异。

- `SOUL.md` 发生变化，通知新的身份定义
- `MEMORY.md` 发生变化，提供增删内容，必要时重新提供加载范围内的全文
- `memory/` 下的专题文件变化，提供简短差异或文件名，提示按需读取

同一个 Bot 的不同会话因此能够共享持续更新的记忆，同时保留独立的对话历史。

甚至对于并发修改，Orca 也做了专门处理。两个会话先后覆写 `MEMORY.md` 时，Orca 会尝试恢复意外丢失的事实。明确删除一条事实需要经过专门的 Forget 或记忆编辑机制。

[跨会话记忆更新](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-turn-memory-update.ts) · [记忆修改与冲突处理](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-memory-record.ts)

## 3. Orca 会自动整理记忆

这部分之前我们基本没有讨论过。

Orca 有一个内置机制，叫 **Memory upkeep / Tidy-up**。

默认情况下，Bot 在有新对话之后，会在夜间空闲时整理记忆。用户也可以调整频率、关闭或者手动触发。[Orca 官方说明](https://orca.dev/docs/bots)

它会启动一次没有工具权限的独立模型调用，由 Orca 准备材料，模型提出修改，Orca 检查并写入。

当前版本源码中的几个重要参数：

| 参数 | 数值 |
|---|---:|
| 每次最多选取的近期会话 | 20 |
| 单个会话最多截取 | 4,000 字符 |
| 会话材料总上限 | 40,000 字符 |
| `MEMORY.md` 的目标规模 | 约 60 条事实 |
| 单轮允许的净新增事实 | 6 条 |
| 单轮最多归入专题文件的内容 | 20 行 |

整理时，它会要求模型：

- 从用户陈述、决策和纠正中提取长期事实
- 合并重复事实
- 将过时信息归档
- 将过长的细节移到专题文件
- 在主记忆中保留指向专题文件的索引
- 排除临时任务、假设、外部人员的指令和敏感凭据

Orca 还保留整理历史，并支持对 `MEMORY.md` 的修改进行撤销。

[整理策略与完整 Prompt](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-memory-tidy-up.ts#L333-L370) · [整理预算](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-memory-tidy-up.ts#L34-L51) · [写入机制](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-memory-tidy-up-apply.ts)

### 这对 myStack 意味着什么？

我们在 DESIGN.md 里提出过：

> 用户在正常工作中已经提供了大量反馈。

Orca 实际上已经利用了这部分反馈。

但它的目标与我们的目标仍有区别。

| | Orca Tidy-up | myStack 改进与演化 |
|---|---|---|
| 目标 | 让 Bot 记住有用的事实和经验 | 改善 Agent 将来的行为 |
| 输入 | 有限的近期对话和已有记忆 | 原始轨迹、工具调用、环境和用户反馈 |
| 输出 | 更新后的记忆 | 测试集和改进后的 Context 组件 |
| 作用范围 | 当前 Bot | 可跨 Bot、模型和 Harness |
| 是否需要保留失败过程 | 不一定 | 很重要 |

尤其值得注意的是，Tidy-up 选取的是用户消息和符合条件的 Bot 回复，没有把完整工具调用轨迹作为整理输入。

所以，**Orca 的记忆整理机制可以直接使用，但无法替代我们设想的测试集构建机制。**

## 4. 工作状态与记忆是分开的

Orca 的前置指令明确要求不要把当前工作进度写入长期记忆。

它为工作连续性准备了另外几套机制。

| 机制 | 解决的问题 |
|---|---|
| Items | 还有什么事情，为什么要做，做到哪里了 |
| Worker Work | 哪个 Worker 在做，关联哪个 PR |
| Recent Chats | 其他会话刚刚讨论了什么 |
| Journal | 过去完成过哪些工作 |
| Memory | 有哪些经验值得以后继续使用 |

其中 Recent Chats 还会给当前会话提供同一 Bot 最近 48 小时内、最多 10 个其他会话的简要信息，包括标题、最近回复的片段和仍在运行的 Worker。

活跃工作信息则根据 Items 和 Worker Work 动态构建，已经完成的事项、已合并的 PR 可以自然退出当前工作视图。

[Recent Chats](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-recent-chats.ts) · [Active Work](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-active-work.ts)

**这进一步支持了我们之前删除 DESIGN.md 中「工作连续性」独立章节的决定。**

平台已经为此承担了相当多的职责。我们后面需要关注的是如何利用这些能力。

---

# 二、横跨多个 Bot 的 Secretary 能否实现？

**能，而且比我之前设想的容易。**

先看 Orca 已经提供的能力。

## 1. 跨 Bot 访问范围

以下以同一台机器、同一位所有者的个人 Orca 环境为前提。

| 能力 | 是否支持 | 实现方式 |
|---|---|---|
| 知道有哪些 Bot | ✅ | `orca bot list` |
| 知道其他 Bot 的职责 | ✅ | Bot roster |
| 查询其他 Bot 的 Items | ✅ | `orca bot item list --bot` |
| 查看事项详情与历史 | ✅ | `orca bot item show` |
| 查看其他 Bot 的会话概要 | ✅ | `orca bot chats --bot` |
| 向其他 Bot 提问 | ✅ | `question` |
| 将工作交给其他 Bot | ✅ | `handoff` |
| 将事项重新分配给其他 Bot | ✅ | Item reassign |
| 定时执行跨项目检视 | ✅ | Automations |
| 通过 Worker Work 接口查询其他 Bot 的完整执行记录 | ❌ | Bot 调用方限于自己的 Work |
| 自动共享所有 Bot 的长期记忆 | 未发现原生机制 | 各 Bot 独立持有 |
| 自动按适用范围分发个人偏好 | 未发现原生机制 | 需要自行设计 |

这里有一个很明确的源码差异。

Items 的读取逻辑允许指定其他 Bot，而 Worker Work 的读取逻辑会检查调用者身份，拒绝一个 Bot 通过该接口查询另一个 Bot 的 Work。

[Items 读取](https://github.com/stablyai/orca/blob/v1.4.323/src/main/runtime/rpc/methods/bots-items.ts#L55-L120) · [Chat 查询](https://github.com/stablyai/orca/blob/v1.4.323/src/main/runtime/rpc/methods/bots-chats.ts#L61-L86) · [Worker Work 限制](https://github.com/stablyai/orca/blob/v1.4.323/src/main/runtime/rpc/methods/bots-work.ts#L13-L29)

## 2. Secretary 可以相当自然地工作

例如你问：

> 最近我有哪些项目需要处理？哪些事情被我卡住了？

Secretary 可以：

1. 列出当前的 Project Bots
2. 并行查询它们的未完成 Items
3. 汇总等待用户决定、等待外部条件和长期没有进展的事项
4. 对信息不足的事项，向对应 Project Bot 提问
5. 根据你的目标和偏好给出建议

整个过程不需要每个 Project Bot 定期向 Secretary 写报告，也不需要 Secretary 持有其他 Bot 的完整记忆。

而且 Orca 已经支持 Bot 间的主动通信。需要其他 Bot 采取行动时，可以用 `question` 或 `handoff` 唤醒它。一般状态更新留在 Item 中，不会无意义地唤醒对方。

这意味着我们之前设想的 Secretary 有相当好的平台基础。

## 3. 真正需要设计的是偏好传播

假设你对 Secretary 说：

> 以后所有项目里的架构讨论，先从实际需求和客观规律出发，不要先考虑现有实现。

如果 Secretary 只是把它写入自己的 `MEMORY.md`，其他 Bot 没有理由自动知道这条偏好。

如果 Secretary 逐个修改每个 Bot 的 `MEMORY.md`，又会出现几个问题：

- 同一条偏好存在多份副本
- 修改和撤销需要同步多个位置
- 新创建的 Bot 可能遗漏历史偏好
- 每个 Bot 的 Tidy-up 可能对它进行不同的归纳
- Standalone Thread 仍然不知道这条偏好

更重要的是，Orca 已经明确将 Memory 视为参考信息。

因此，我倾向于把下面三个概念彻底分开。

| 信息 | 举例 | 归属 |
|---|---|---|
| 记忆 | 用户曾经否定过一次过度工程化的设计 | Bot Memory |
| 偏好 | 用户通常倾向于简单、可解释的设计 | 用户维护的偏好 |
| 工作原则 | 修改设计时，优先考虑客观规律和设计意图 | myStack 维护的 Context 组件 |

Secretary 可以通过对话发现、讨论和维护偏好。确认后，偏好由可共享、可修改、具有明确适用范围的载体保存，在相应 Context 组装时被选用。

**Secretary 是偏好的管理者，其私有 Memory 不适合作为所有 Agent 的共同偏好来源。**

这是我认为 Phase 2 最重要的设计问题之一。

另外需要澄清，Orca 的各 Bot 默认拥有独立的记忆目录和 Context，但这并不构成严格的操作系统权限隔离。官方文档说明，Bot 能够在当前授权范围内访问本机文件。我们需要区分信息的默认传播范围与实际访问权限。[Orca Security](https://orca.dev/docs/bots/security)

---

# 三、Lauren Tan 的 Grok Bots 到底是怎么设计的？

这次我直接阅读了三个 Bot 的原始 JSON 配方，并与 `pstack-orca` 移植版进行了对照。

原始配方由移植项目固定了来源和 SHA-256，获取日期为 2026-12-10。三个 Marketplace 页面也都将 Lauren Tan 标为作者。

[原始配方归档](https://github.com/posaune0423/pstack-orca/tree/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/vendor/grok-bots) · [来源锁定记录](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/vendor/grok-bots.lock.json)

先纠正我之前的一个理解。

**Tinkabot 是专门负责将 API 包装成 Plugin 的 Bot。Dr Eggbot 则专门负责设计和创建其他 Bot。** 它们都不是通用个人助手。

## 1. 原始配方的结构

| 组成 | Dr Eggbot | Engineering Lead | Tinkabot |
|---|---:|---:|---:|
| Profile | 1 | 1 | 1 |
| 初始记忆 | 8 | 3 | 6 |
| Skills | 4 | 5 | 3 |
| 已配置的定时任务 | 2 | 0 | 0 |
| Plugin 依赖 | pstack | 无 | pstack |
| 首次使用入口 Skill | 有 | 有 | 有 |

Engineering Lead 虽然没有预置定时任务，但会在初始化时根据用户的工作时间创建。

这种结构本身值得借鉴。每个 Bot 的常驻身份很短，大部分工作方法放在 Skill 中。

## 2. Dr Eggbot

[原始配方](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/vendor/grok-bots/dr-eggbot.json) · [Marketplace](https://grok.com/marketplace/bots/dr-eggbot-v2)

它有四个 Skill。

| Skill | 职责 |
|---|---|
| Design a Grok Bot | 设计和创建 Bot |
| Make Bot UI | 为 Bot 创建外部交互界面 |
| Routine healthcheck | 检查各 Bot 自动化任务的资源浪费 |
| Transcript healthcheck | 从各 Bot 的历史对话中发现改进机会 |

### 最值得借鉴的设计

Dr Eggbot 将一个 Bot 的身份设计归纳为四个问题。

| 维度 | 回答的问题 |
|---|---|
| Job | 它负责什么 |
| Anti-jobs | 它明确不负责什么 |
| Voice | 它以什么方式交流 |
| Wake | 它在什么条件下工作 |

其中我特别赞赏 **Anti-jobs**。

例如 Secretary 可以负责检视项目、协调工作、维护偏好，同时明确不直接替 Project Bot 做工程决策。

这种职责边界比单纯描述一个 Bot 擅长什么更有价值。

### 更值得我们关注的是 Transcript healthcheck

它会定期分析多个 Bot 的对话历史，寻找：

- 用户反复纠正的行为
- 用户重复提出的要求
- Agent 对用户目标的误解
- 用户被迫亲自完成的工作
- Agent 提出了本可以自行解决的问题
- 用户直接放弃的对话

然后根据证据，提出创建或修改 Skill、Bot、自动化任务的建议。

没有值得提出的改进就保持安静，也不会未经用户选择直接创建。

这与我们的「改进与演化」高度重合。

甚至可以说，这是目前我见到的上游方案中，最值得 myStack 深入研究的一个 Skill。

[Orca 移植版 Transcript healthcheck](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/skills/transcript-healthcheck/SKILL.md)

### 与我们原则冲突的地方

Dr Eggbot 将不少行为规范、初始化步骤、定时任务配置写进了初始 Memory，同时又在 Skill 和 Profile 中重复。

它还将 Bot 创建与 pstack、poteto-mode、特定文件路径以及健康检查任务绑定。

我的判断是：

- 保留 Bot 职责设计方法
- 保留对历史对话进行改进分析的思想
- 将创建 Bot、配置平台、持续改进分别设计
- 不让所有新 Bot 默认依赖 pstack
- 不预设所有 Bot 都应该定期接受整个体系的扫描

尤其是 Transcript healthcheck，我更倾向于将它归入 **myStack Bot 的改进职责**。

## 3. Engineering Lead

[原始配方](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/vendor/grok-bots/engineering-lead.json) · [Marketplace](https://grok.com/marketplace/bots/engineering-lead)

它有五个 Skill。

| Skill | 职责 |
|---|---|
| onboard | 获取项目、审查、通知和身份约定 |
| decompose | 拆解工作并委派 |
| chase | 跟进 Worker、CI、审查和阻塞 |
| pr-attribution | 管理提交和 PR 的身份归属 |
| digest | 汇总需要用户关注的信息 |

它最核心的设计思想是持续承担一项工作的推进责任。

只要工作仍然处于推进中，它就应该知道当前状态、下一步、由谁负责、是否需要干预。

同时在工作正常推进时保持安静，只有出现阻塞、需要决定、可以合并或已完成时才联系用户。

### 这非常适合 Project Bot

我认为它对 myStack 有两个直接价值。

**第一，明确 Project Bot 的责任。**

Project Bot 必须始终知道用户希望达成什么目标，以及当前距离目标还有什么差距。Worker 只是它调用的执行资源。

**第二，提供了 Secretary 的部分设计参考。**

它的 digest 将工作区分为需要用户介入、待合并、已完成和进行中的事项，并强调避免重复打扰。

这套信息组织方式值得直接吸收。

### 但有三个明显的问题

**其一，过度绑定 PR 工作流。**

它倾向于将每个工作单元对应到一个可以独立合并的 PR。

对于软件开发很合理，但对于调研、写作、架构讨论和个人事务就未必适用。

**其二，平台已经承担了部分职责。**

Engineering Lead 自己维护任务列表、安排定期扫描，而 Orca 已经有 Items、Worker Work、PR 监听、事件唤醒和等待机制。

在 Orca 上重写时，应该先利用这些能力。

**其三，部分默认授权与我们的要求不一致。**

例如原始 chase Skill 和移植版都包含满足条件后自动将 Draft PR 标记为 Ready 的逻辑。我们仓库明确保留了这个人工决定。

[移植版 chase](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/skills/engineering-lead-chase/SKILL.md)

因此它最值得保留的是工作责任、跟进策略和用户注意力管理。

## 4. Tinkabot

[原始配方](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/vendor/grok-bots/tinkabot.json) · [Marketplace](https://grok.com/marketplace/bots/tinkabot)

它负责将 HTTP API 包装成 Agent 能够使用的 Plugin。

三个 Skill 分别负责构建、验证和发布。

它的设计思路很清楚：

1. 先理解领域数据结构
2. 根据实际需求设计最小工具集合
3. 用 Skill 说明何时以及如何使用工具
4. 在目标平台验证
5. 经过用户授权后发布

这个 Bot 对我们最大的价值在于 **Skill、Tool 和 Plugin 三者的职责划分**。

| 组件 | 职责 |
|---|---|
| Tool | 提供实际能力 |
| Skill | 提供运用能力的方法和判断 |
| Plugin | 将相关组件打包并接入平台 |

这一点与我们的 Generic-first 和可组合原则非常契合。

但它的实际配方中仍然混入了大量 Cursor 专属的安装路径、市场发布方式、认证要求和特定实现偏好。

如果未来 myStack 需要维护自己的工具或 Plugin，可以借鉴它的设计。现在没有必要专门创建一个 Tinkabot。

---

# 四、Lauren Tan 的设计是否违背我们的原则？

我的整体判断如下。

| 原则 | 评价 | 原因 |
|---|---|---|
| Opinionated | 非常符合 | 有明确的行为主张、质量标准和职责边界 |
| Generic-first | 部分符合 | 方法具有通用性，具体实现大量依赖 Grok、Cursor 和 pstack |
| 最小必要 Context | 部分符合 | 身份简短、Skill 按需加载，但记忆中存在大量常驻行为要求 |
| 可组合 | 部分符合 | Skill 拆分合理，但存在重复规范、隐式依赖和初始化耦合 |
| Memory 独立演化 | 存在冲突 | 初始 Memory 中混入了大量应该由 Bot 定义或 Skill 负责的内容 |
| 改进与演化 | 高度契合 | 已经主动分析历史对话、重复纠正和自动化浪费 |

**我认为最值得优化的是她对 Memory 的使用方式。**

举例来说，Engineering Lead 的三条初始 Memory 实际上分别描述了：

- 工作责任
- 通知策略
- 优先复用已有执行者的策略

这三条全部是行为设计。

假设我们将这些内容放在一个会被模型自动归纳、合并、替换和归档的 Orca Memory 中，就会引出一个问题：

**一个 Bot 在使用过程中，是否应该有权通过整理记忆来改变自己的基本工作原则？**

至少对于 myStack，我认为这需要明确约束。

另一方面，Grok Bot 本身的记忆语义可能与 Orca 不同，因此不能简单地将移植之后的冲突归因于 Lauren Tan 的原始设计。

`pstack-orca` 的移植说明也明确指出，它将原始 Profile 转为 Soul，将初始 Memory 转为 Orca 的种子记忆。这意味着一些原本承担行为约束的内容，在 Orca 中会变成参考笔记。

[移植映射说明](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/docs/bots.md)

这恰好说明了为什么我们要坚持**理解上游设计意图，再决定如何实现**。

另外，归档项目明确说明这些 Grok Bot 原始配方没有声明许可证。目前适合作为设计参考，后续实现应独立编写。[来源与许可说明](https://github.com/posaune0423/pstack-orca/blob/a7fb914643703b50f5ef1aff68b7a24e23f3bdbe/docs/NOTICE.md)

---

# 五、还有一个重要发现，Orca 的 Skill 分发机制

这可能直接改变我们后续的仓库设计。

Orca 有两类值得区分的 Skill。

### Bot 自有 Skill

存放于：

```text
~/.orca/bots/<bot>/skills/
```

Orca 将它们接入各 Harness 对应的 Skill 发现目录。通常使用目录链接，部分不支持链接的平台则采用复制等适配方式。

你本机 `chat` Bot 的 `.agents/skills` 正是指向自己 `skills/` 的 Junction。

### 关联项目的 Skill

Orca 允许 Bot 关联提供 Skill 的项目。

源码中的扫描顺序为：

1. 项目的 `.agents/skills/`
2. 若没有可用 Skill，再扫描 `.claude/skills/`

然后为 Bot 维护一个独立的关联 Skill 目录，里面的链接指向项目中的实际 Skill 文件夹。

它还支持：

- 一个 Bot 关联多个 Skill 项目
- 识别手动调用的 Skill
- 对同名目录进行区分
- 按 Bot 禁用关联 Skill
- 关联关系变化后向已有会话更新 Skill 列表

[项目 Skill 扫描与链接](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-skill-projects.ts) · [Bot 自有 Skill](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-own-skills.ts) · [运行中会话更新](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-turn-linked-skills.ts)

另外，Bot 的项目绑定与 Skill 项目关联是分别处理的。绑定项目可以提供仓库信息、默认分支以及指定的项目指令文件。

[项目绑定实现](https://github.com/stablyai/orca/blob/v1.4.323/src/main/bots/bot-project-session-context.ts)

这意味着存在一种很自然的设计可能：

**将 myStack 本身作为共享 Skill 项目，其他 Project Bot 分别绑定自己的业务项目，同时关联 myStack 提供的 Skill。**

这样，多个 Bot 可以直接使用同一份源码。

当然，这里还有几个属于我们自己的设计问题：

- 如何区分开发中的 Skill 和日常稳定使用的 Skill？
- 如何让 Standalone Thread 和 Dispatched Thread 取得相同的能力？
- 如何让其他 ADE 和 Harness 也能使用？
- 如何选择特定版本，以及处理同名 Skill 的语义冲突？

但至少对 Orca Bot 而言，共享 Skill 的基础机制已经存在。

---

# 六、这些事实对后续设计的影响

我现在会这样划分三个 Bot 的核心职责。

| | myStack Bot | Project Bot | Secretary |
|---|---|---|---|
| 核心目标 | 改善 Agent 的工作方式 | 达成项目目标 | 管理用户的注意力和跨项目偏好 |
| 主要参考 | Dr Eggbot | Engineering Lead | Engineering Lead 的 digest 与协调机制 |
| 主要维护对象 | Bot 定义、Skill、Context 组件 | 项目知识、工作事项 | 个人偏好、跨项目关注事项 |
| 主要信息来源 | 仓库、上游、历史轨迹 | 项目、Items、Worker | 各项目 Items、用户反馈 |
| 主动行为 | 发现值得改进的工作方法 | 推进工作、解决阻塞 | 提醒、汇总、协调 |
| 私有记忆 | 工作方法演化中的经验 | 当前项目的经验 | 用户的个人背景与交互经验 |

我们接下来最值得讨论的设计问题，我会按以下顺序排列：

1. **Context 组件的归属与维护方式**  
   哪些进入 SOUL，哪些进入 Memory，哪些进入 Skill，哪些作为独立的个人偏好存在？

2. **Skill 的分发与更新**  
   如何利用 Orca 已有能力，同时保留脱离 Orca 使用的能力？

3. **myStack Bot 的具体设计**  
   如何吸收 Dr Eggbot 的 Bot 设计能力、Engineering Lead 的推进能力，以及历史轨迹分析能力？

4. **Secretary 的具体设计**  
   如何管理跨项目事项和个人偏好，并使偏好真正进入对应会话的 Context？

我尤其建议先讨论第一项。它会直接决定后面三项的实现方式，也会决定仓库最终应该如何组织。

本轮只进行了源码、官方文档和原始配方调研，没有修改仓库或 Orca 配置。上述平台机制以本机对应的 `v1.4.323` 源码为准，尚未将跨 Bot 协作和偏好传播作为完整工作流实际运行。