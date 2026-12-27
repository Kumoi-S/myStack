# myStack

## 项目定位与设计目标

myStack 维护个人的 Agent 工作方法。用户在一处调整偏好或改进 Skill，选用它的会话就能沿用这次修改。每个项目仍能独立选择自己的工作方式

工作进展随事项保留。更换会话或执行环境后，用户可以接续同一事项，也可以追溯当时使用的 Context 和执行结果，改进后续工作

## 交互模型

每个项目有一个 Project Bot。Bot 定义列出可用的 Context 来源和选择规则。**每个会话（Session）按当前事项组装自己的 Context**

用户可以直接进入任意项目会话。图中各组交互可独立发生。实线表示直接交互，虚线表示接收方按需引用的内容

```mermaid
sequenceDiagram
    actor U as 用户
    participant D as Standalone<br/>Session
    participant S as Secretary<br/>Bot Session
    participant M as myStack Project<br/>Bot Session
    participant P as Project<br/>Bot Session
    participant W as Worker<br/>Session
    participant V as Verifier<br/>Session
    U->>S: 设置偏好和适用范围
    U->>P: 讨论目标与要求
    S-->>P: 适用的个人偏好
    M-->>P: Bot 定义与共享 Skill
    Note over P: 结合项目约定、记忆和事项<br/>组装 Context
    P->>W: 目标、相关偏好与 Skill
    W->>P: 交付物与执行结果
    P->>V: 验收标准、交付物与证据
    V->>P: 独立结论
    P-->>S: 事项进展与待决问题
    S->>U: 跨项目提醒与建议
    U->>M: 反馈与复盘请求
    P-->>M: 相关会话与执行轨迹
    W-->>M: 实际输入和执行结果
    M-->>P: 修订后的定义与 Skill
    U->>D: 独立工作
    D-->>P: 关联到事项的成果
```

**偏好共享**　用户在 Secretary Bot Session 中指定偏好适用的项目、Bot 或事项。其他会话在下一次组装时引用范围内的最新偏好，原始对话和私人记忆留在 Secretary

**方法复用**　myStack Project Bot Session 可以修改 Bot 定义和共享 Skill。前者影响同一 Bot 的各个会话，后者影响所有选用该方法的会话

**跨项目跟踪**　Secretary 查阅各项目的事项记录，汇总进展并建议协作。用户决定是否发起协作、共享哪些材料

## Context 模型

### 会话如何组装 Context

| 组装时机 | 输入 | 进入 Context 的内容 |
| --- | --- | --- |
| 建立会话 | Bot 定义、项目约定、个人偏好 | 身份与职责、常驻原则、适用于该 Bot 和项目的约束与偏好 |
| 开始或接续事项 | 用户要求、事项记录、适用于该事项的偏好、Bot 记忆 | 当前目标、有效决定、进展、与事项相关的偏好和经验 |
| 选择方法 | 项目与 Bot 提供的 Skill 索引 | 选中的 Skill 及其引用的知识、原则和工具说明 |
| 委派任务 | 当前事项、Role、选定的工作方法 | 接收方履行职责所需的要求、材料和方法 |

Project Bot Session 默认负责协调。Worker Session 和 Verifier Session 各自组装 Context，可以选用不同的 Harness 和模型。前者需要执行方法和材料，后者依据原始证据独立验收。两者只接收与职责相关的偏好和约束，默认不继承发起方的整段对话或长期记忆

### Memory 和 Skill 的作用域与生命周期

| 维度 | Memory | Skill |
| --- | --- | --- |
| 归属 | 各 Bot 独立持有，实际内容由运行环境保存 | 共享方法由 myStack 维护，项目专用方法由项目维护 |
| 可见范围 | 同一 Bot 的会话可以查阅相关记忆，其他 Bot 默认隔离 | 项目和 Bot 分别选择提供哪些 Skill，同一个 Skill 可供多个 Bot 复用 |
| 进入会话 | 会话按当前事项检索相关记忆 | 可用的 Skill 提供索引，会话选用时才加载具体方法 |
| 跨会话延续 | 会话结束、切换 Harness 或更新 Bot 定义时保留已有记忆 | Skill 源码独立于会话存在，新会话按需重新选择，上一会话的调用不自动延续 |
| 更新与失效 | 随经验积累补充和修正，过时的内容从有效记忆中移除 | 修改源码后由引用方重新加载。单个 Bot 可以停用某个 Skill，不影响其他使用者 |

一段经验可以留在某个 Bot 的记忆里，也可以从中提炼出共享 Skill。其他会话复用的是提炼后的方法，项目背景和记忆由使用方提供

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

## 工作连续性

**事项**是跟踪目标和进展的单位。一个事项可以由多个会话接续或并行推进，每个会话可以发起多次**执行（Run）**

```mermaid
classDiagram
    direction LR
    class Item["事项"]
    class Session["会话"]
    class Run["执行"]
    class Trace["执行轨迹"]
    class Artifact["交付物"]
    class Review["验收记录"]
    Item : 目标与进展
    Item : 决定与待决问题
    Session : 对话上下文
    Run : 执行状态
    Trace : 输入与操作
    Trace : 执行结果
    Artifact : 内容与版本
    Review : 证据与结论
    Item -- Session : 关联
    Session --> Run : 发起
    Run --> Trace : 产生
    Item --> Artifact : 引用
    Artifact -- Review : 对应
```

更换会话或 Harness 后，新会话从事项记录恢复进度，按需查阅原始讨论和执行轨迹。执行状态属于单次运行，验收结论对应交付物的具体版本，事项状态反映整体目标的进展

## 改进与演化

myStack 的 Project Bot 可以兼任改进 Bot。复盘时，通过事项记录找到相关会话和执行轨迹，结合用户反馈和以往错误，对照预期与实际加载的 Context。缺少必要信息时检查适用范围和组装规则，信息齐全但方法有误时检查对应的 Skill

运行环境尽量直接引用 myStack 中的源码。修改后重新加载，在实际工作中试用，通过 Git 查看差异或回退。更新共享组件时保留各 Bot 的记忆和各项目的事项记录

## 平台适配

| 层次 | 职责 |
| --- | --- |
| myStack | 定义工作方法、Bot 身份、Context 选择规则和协作约定 |
| ADE / Orchestrator | 管理 Bot 与多个并行会话，负责派发、调度、唤醒和事项记录 |
| Harness | 加载实际执行所需的 Context，与模型交互，调用工具并返回结果 |

用户也可以在 Harness 中直接开启 Standalone Session。仅靠项目约定、项目 Skill 和用户指导即可工作。独立会话的成果可以关联回项目事项

平台适配以能力为边界。Role 可以通过委派时传入的 Context 表达。事件唤醒依赖实际的调度能力，由运行平台或配套工具提供

以 Orca 为例，可以用 Item 承载事项记录，沿用平台已有的状态表达进展。更换 ADE 后，只要能找到同一事项的决定、产物和验收证据，就可以换用其他记录方式
