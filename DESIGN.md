# myStack

## 项目定位与设计目标

myStack 维护个人的 Agent 工作方法。各项目按需选用同一套原则和 Skill，用户决定个人偏好在哪些范围内生效，每个 Bot 独立积累记忆

## 交互模型

![用户与 myStack Bot、Secretary、Project Bots 及两类 Thread 的交互](.github/assets/design-interaction.drawio.png)

Worker、Verifier 等是 Dispatched Thread 在一次任务中承担的 Role

myStack Bot 维护 Bot 定义和共享组件。修改 Bot 定义会影响对应 Bot 的会话，修改共享 Skill 则影响所有重新加载它的使用方

## Context 的组成与组装机制

每个 Bot 会话和 Thread 独立组装 Context。下图以 Orca 和 Codex 为例

![Bot、Dispatched Thread 和 Standalone Thread 各自的开发者提示词、消息与工具定义](.github/assets/design-context.drawio.png)

委派时，Project Bot 通过 `TASK` 传递任务所需的 Context。受派 Thread 默认不继承发起方的完整对话和私有记忆

Orca 实现参考　[Bot 前置指令](https://github.com/stablyai/orca/blob/main/src/main/bots/turns/bot-preamble.ts) · [派发消息](https://github.com/stablyai/orca/blob/main/src/main/runtime/orchestration/workers/launch/worker-dispatch-preamble.ts)

### 偏好的适用范围

同一用户在不同项目中的偏好可能不同。用户通过 Secretary 指定一条偏好适用的 Bot、项目或事项。匹配的 Bot 在下次组装 Context 时取用最新偏好，委派时只传入与任务有关的部分。Secretary 的原始对话和私有记忆留在原处

### Memory 和 Skill 的作用域与生命周期

| 维度 | Bot Memory | Skill |
| --- | --- | --- |
| 归属 | 各 Bot 独立持有，由运行环境保存 | myStack 维护共享 Skill，项目维护专用 Skill |
| 可见范围 | 同一 Bot 的会话可查阅，其他 Bot 和受派 Thread 默认隔离 | 项目和 Bot 分别选择可用的 Skill |
| 加载 | 会话取得记忆索引，按事项检索相关经验 | 先提供索引，选用时读取 `SKILL.md` 和所需的引用资料 |
| 跨会话延续 | 会话结束、切换 Harness 或更新 Bot 定义时保留记忆 | 源码独立于会话存在，每次会话自行选择 |
| 更新与失效 | 由所属 Bot 补充、修正或移除过时内容 | 引用方重新加载后使用新版，单个 Bot 可独立停用 |

为避免把一个项目的判断直接套用到另一个项目，Bot 只把可复用的方法提炼成共享 Skill，原始记忆仍由该 Bot 持有。其他 Bot 复用方法时，由各自的项目提供背景和约束

## Context 组件的设计与构造原则

- **Opinionated**　以 myStack 希望得到的行为为准。借鉴上游时，先理解原作者要解决的问题，再决定采用哪些做法
- **Generic-first**　优先写清目标、约束和判断标准，让 Agent 根据环境选择工具。只有依赖特定平台能力的部分才单独适配
- **最小必要 Context**　每条指令都应能说明它会改变哪个判断或动作。只在需要它的范围内加载，避免为了少数例外增加所有会话的负担
- **可组合**　每条要求只在一处维护。Skill 引用可复用的原则和知识，项目约定与个人偏好由会话注入，避免把某个项目的选择固化到共享方法里

### 修改与审查

**myStack 的设计意图 > 上游的设计意图 > myStack 的既有实现 > 上游的既有实现**

myStack 的使用目标可能与上游不同，已有实现也可能偏离原意。修改和审查组件时，按上述顺序核对设计依据。这一顺序不决定运行时的指令优先级

## 改进与演化

模型对 Prompt 敏感。即使初始 Context 和环境相同，执行轨迹也可能截然不同。为一个模型调好的 Skill，换个模型或 Harness 就可能失效

要实现高效、Human-Attention-Free 的改进与演化，myStack 需要自己的测试集，明确**面对什么问题，希望 Agent 最终达成什么目标**。在给定的目标和约束下，Agent 可以依据评测结果，针对当前模型和 Harness 自行优化 Context 组件

### 测试集的构建

构建个人测试集面临四个问题

1. **记录与正常工作的矛盾**　事后记录可能丢失关键的中间状态，实时记录又会打断用户的思路，改变原本的交互过程
2. **评判标准的时效性**　随着技术演进和用户认知变化，过去的最佳实践可能成为反模式
3. **冷启动与样本偏差**　早期样本少，质量不稳定，分布也可能偏向少数任务，难以支撑可靠的评测
4. **过拟合**　把测试用例直接写进 Skill 可能损害通用性，但在写作等任务中，提供仿写示例又可能是最有效的提示方式

后三个问题可以在持续使用中逐步改善。第一个问题更紧迫，一旦关键状态丢失，事后可能再也无法还原。如何在不打断用户的情况下保留这些信息，仍是开放问题

### 原始轨迹的保留与复用

用户在正常工作中已经提供了大量反馈。例如，用户修改 Agent 产出的部分文档，再要求 Agent 照着修改其余部分，就提供了一次示范

这些反馈分散在对话、工具调用、文件状态变化和用户操作中。**我们往往只有事后才知道哪些信息重要**

因此，myStack 将原始轨迹的采集、测试集的构建与 Context 组件的优化解耦。**保留原始轨迹的优先级高于构建测试集**

事后重建任务过程时，优先利用 Harness 的会话记录、工具调用及其结果，结合 Git 和代码托管平台的历史记录。对于这些记录难以还原的关键状态，myStack 需要支持低干扰的补充保存。用户可以主动发起，Bot 也可以提醒用户，经用户允许后再保存

原始轨迹可以长期复用。测试集是依据特定时期的目标、偏好和评测方法，从原始轨迹中构建的派生产物。评判标准变化后，可以用同一批轨迹重新构建测试集

## 平台适配

| 层次 | 职责 |
| --- | --- |
| myStack | 定义工作方法、Bot 身份、Context 选择规则和协作约定 |
| ADE / Orchestrator | 管理 Bot 和受派 Thread，负责派发、调度、唤醒和事项记录 |
| Harness | 加载实际执行所需的 Context，与模型交互，调用工具并返回结果 |

Bot 和 Thread 可以使用不同的 Harness。事件唤醒能力需要由 ADE 或其他工具提供
