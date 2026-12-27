# myStack

## 项目定位与设计目标

myStack 维护个人的 Agent 工作方法。各项目按需选用同一套原则和 Skill，用户决定个人偏好在哪些范围内生效，每个 Bot 独立积累记忆

## 交互模型

![用户与 myStack Bot、Secretary、Project Bots 及两类 Thread 的交互](.github/assets/design-interaction.drawio.png)

**Secretary** 负责跨项目跟踪。用户可以和它梳理想法、维护个人偏好，或检视各个项目和 Thread 中需要自己介入的事项

**Project Bot** 负责项目内的讨论、决策与协调。执行层按发起方式区分两类 Thread。用户直接开启 **Standalone Thread**，Project Bot 派发任务时使用 **Dispatched Thread**。Worker、Verifier 等是受派 Thread 在本次任务中承担的角色

**myStack Bot** 根据用户反馈维护 Bot 定义和共享组件，并与 Secretary 和各 Project Bot 同步改动。修改某个 Bot 的定义会影响该 Bot 的会话。修改共享 Skill 会影响所有重新加载它的使用方

## Context 的组成与组装机制

每个 Bot 会话和每个 Thread 独立组装 Context。下图以 Codex 为共同的 Harness，对照 Orca 管理的 Bot、受派 Thread 和直接在 Codex 中开启的 Thread

![Bot、Dispatched Thread 和 Standalone Thread 各自的开发者提示词、消息与工具定义](.github/assets/design-context.drawio.png)

### 不同入口如何取得 Context

- **Bot** 的定义决定长期职责、可用组件和选择规则。以 Orca 为例，`SOUL.md` 和 `MEMORY.md` 随 [Bot 前置指令](https://github.com/stablyai/orca/blob/main/src/main/bots/turns/bot-preamble.ts) 进入开发者提示词。接续事项时，会话从事项记录取得当前目标、已确认的决定与进展
- **Dispatched Thread** 使用执行目录中生效的指令与 Skill。Orca 通过[派发消息](https://github.com/stablyai/orca/blob/main/src/main/runtime/orchestration/workers/launch/worker-dispatch-preamble.ts)交代联络和回报方式。Project Bot 在 `TASK` 中指定 Role、目标、材料、适用约束和验收标准。接收方默认不继承发起方的完整对话和私有记忆
- **Standalone Thread** 从用户消息取得目标与材料，使用当前环境和工作目录下生效的指令与 Skill，无需 Bot 参与

### 偏好的适用范围

用户通过 Secretary 指定一条偏好适用的 Bot、项目或事项。匹配的 Bot 在下次组装 Context 时取用最新偏好，委派时只传入与任务有关的部分。Secretary 的原始对话和私有记忆留在原处

### Memory 和 Skill 的作用域与生命周期

| 维度 | Bot Memory | Skill |
| --- | --- | --- |
| 归属 | 各 Bot 独立持有，由运行环境保存 | myStack 维护共享 Skill，项目维护专用 Skill |
| 可见范围 | 同一 Bot 的会话可查阅，其他 Bot 和受派 Thread 默认隔离 | 项目和 Bot 分别选择可用的 Skill |
| 加载 | 会话取得记忆索引，按事项检索相关经验 | 先提供索引，选用时读取 `SKILL.md` 和所需的引用资料 |
| 跨会话延续 | 会话结束、切换 Harness 或更新 Bot 定义时保留记忆 | 源码独立于会话存在，每次会话自行选择 |
| 更新与失效 | 由所属 Bot 补充、修正或移除过时内容 | 引用方重新加载后使用新版，单个 Bot 可独立停用 |

Bot 可以把经验提炼成共享 Skill。其他 Bot 复用方法时，由各自的项目提供背景和约束，原始记忆仍由原 Bot 持有

## Context 组件的设计与构造原则

- **Opinionated**　以 myStack 希望得到的行为为准。借鉴上游时，先理解原作者要解决的问题，再决定采用哪些做法
- **Generic-first**　优先写清目标、约束和判断标准，让 Agent 根据环境选择工具。只有依赖特定平台能力的部分才单独适配
- **最小必要 Context**　每条指令都应能说明它会改变哪个判断或动作。只在需要它的范围内加载，避免为了少数例外增加所有会话的负担
- **可组合**　每条要求只在一处维护。Skill 引用可复用的原则和知识，项目约定与个人偏好由会话注入，避免把某个项目的选择固化到共享方法里

### 修改与审查

**myStack 的设计意图 > 上游的设计意图 > myStack 的既有实现 > 上游的既有实现**

这条优先级只用于设计和审查组件，不决定运行时的指令优先级。已有实现也可能偏离原意。修改前和审查时都从高到低核对

- 为什么需要这处修改？现有实现背后的设计依据是什么？
- 更高优先级的要求是否已经覆盖了这项需求，或与修改冲突？
- 从设计意图重新写起，能否用一条更简单的规则覆盖多个场景？哪些情况仍然需要明确约束？

## 改进与演化

myStack 需要记录 Agent 的行为在哪里偏离了用户预期，并保留问题发生时的情境。复盘时要能还原当时有哪些材料可用，其中哪些信息进入了 Agent 的 Context，Agent 又据此做了什么

复盘优先利用 Harness 的会话记录和 Git 的版本历史。对两者难以还原的关键状态，myStack 需要支持按需保存，包括当时可用但未纳入版本管理的材料，以及用户在两轮对话之间修改过的文件版本

myStack Bot 结合用户反馈和相关记录，判断哪些问题可以通过调整 Context 的组装规则或工作方法来解决。改进后，应能在相同条件下检验原来的问题是否仍会出现

## 平台适配

| 层次 | 职责 |
| --- | --- |
| myStack | 定义工作方法、Bot 身份、Context 选择规则和协作约定 |
| ADE / Orchestrator | 管理 Bot 和受派 Thread，负责派发、调度、唤醒和事项记录 |
| Harness | 加载实际执行所需的 Context，与模型交互，调用工具并返回结果 |

Bot 和 Thread 可以使用不同的 Harness。平台能直接表达 Role 时使用对应能力，也可以在委派消息中说明职责。事件唤醒需要 ADE 或配套工具提供调度能力
