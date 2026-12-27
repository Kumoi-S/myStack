# myStack 重构计划

这份临时计划跟踪重构进度。设计取舍以 [DESIGN.md](DESIGN.md) 为准。完成一项就勾选并附上调研结论、设计决策或 PR。重构结束后移除本文件，长期有效的结论归入相应文档

**当前**　Phase 2。先弄清 Orca 的记忆机制和跨 Bot 协作边界，并行研究上游 Bot，据此设计 Skill 分发方式、myStack Bot 和 Secretary。完成 Phase 4 后再决定是否扩大投入

## Phase 0　结束旧实验

- [x] 关闭 [#42](https://github.com/Kumoi-S/myStack/pull/42) 和 [#43](https://github.com/Kumoi-S/myStack/pull/43)，不合并。保留实验分支，独立忠实性审查的设计可从 #43 回查
- [x] 通过 [#44](https://github.com/Kumoi-S/myStack/pull/44) 将[暂停语义 IR 的理由](releases/codex-noCloud/processing/experiments/README.md)合入 main，保留现有发行版

## Phase 1　明确设计方向

- [x] [DESIGN.md](DESIGN.md) 经审阅后随 [#45](https://github.com/Kumoi-S/myStack/pull/45) 合入 main，明确交互模型、Context 组装与隔离、组件设计原则和改进方向

## Phase 2　对齐事实，确定设计

沿用已有的 [Context 组装图和源码调研](DESIGN.md#context-的组成与组装机制)。结合文档、源码和现有会话记录说明关键机制，注明来源和版本。只有现有证据不足、答案又会改变设计取舍时，才做针对性实验

### 对齐事实

- [ ] **Orca 的记忆系统**　从一次经验写入到下一次被使用，谁负责记录、整理、检索和更新？`MEMORY.md`、`memory/`、会话历史和 Harness 自身的记忆各起什么作用？换会话、换 Harness 或更新 Bot 定义后，哪些信息仍然可用？
- [ ] **跨 Bot 的 Secretary 是否可行**　结合 Items、Chats、Worker Work 的可见范围和 Bot 间的通信机制，说明 Secretary 能直接查到什么、哪些信息需要 Project Bot 提供，以及能否在不汇集各 Bot 私有记忆的前提下跨项目检视和提醒
- [ ] **Lauren Tan 的 Grok Bots**　结合原始材料和 `pstack-orca` 等移植版本，逐个分析 Dr Eggbot、Engineering Lead 和 Tinkabot。对照 [Context 组件的设计原则](DESIGN.md#context-组件的设计与构造原则)，区分原作者的设计、移植时的取舍和平台限制，说明哪些值得沿用、改写或舍弃，以及改动能带来什么收益

记录上游材料的许可范围。许可未明确前，不将原始配方纳入发行内容

### 确定设计

- [ ] **Skill 分发与更新**　确定共享和项目专用 Skill 各在哪里维护，Bot、Dispatched Thread 和 Standalone Thread 如何选用、更新和停用，如何处理同名冲突。据此决定现有 release 流程保留哪些职责
- [ ] **myStack Bot**　明确它如何维护 Bot 定义和共享组件，哪些判断交给用户，哪些工作可以委派。划分 Bot 身份、项目约定、Skill 与运行时记忆的边界，说明如何更新定义并保留各 Bot 已积累的状态
- [ ] **Secretary**　设计跨项目检视、提醒和个人偏好维护。说明一条偏好从用户指定适用范围，到进入相关 Bot 和 Thread 的 Context，再到修改或撤销的全过程
- [ ] **与支持 Bot 的 ADE 衔接**　以 Orca 为例，说明上述设计依赖哪些平台能力，哪些约定由 myStack 维护。换用其他 ADE 时，列明可直接复用的部分和需要重新适配的部分

### 调研后的仓库调整

- [ ] 等上述调研和设计取舍明确后，再编写 `README.md`、修订 `AGENTS.md`，按需调整 CI 规则。只把稳定的约束纳入自动检查

## Phase 3　手动创建 myStack Project Bot

- [ ] **理解项目**　让 Bot 从仓库、实验记录和上游材料中说明为什么撤回 rebuild、为什么暂停 IR，以及哪些问题仍未决定
- [ ] **完成真实工作**　用 Item 跟踪一次小修改，委派 Worker 实现，安排独立验收，按仓库规则提交 Draft PR 并附验收证据
- [ ] **跨会话接续**　另开会话，让 Bot 找到原事项、已完成的工作、验收证据和下一步，无需用户重述背景。若做不到，先解决接续问题再扩大重构范围

## Phase 4　用四个样本验证重构方法

先读完整内容，追踪显式和隐式依赖、调用方及平台能力，再判断哪些行为值得保留、能否通用化。每个样本记录取舍、理由和验证结果

- [ ] [im-lost](sources/mine/im-lost/SKILL.md)　独立观察者如何取得对话？哪些平台差异可以省去？
- [ ] [checkpoint](sources/mine/checkpoint/SKILL.md)　离开 Side Chat 后，能否只读评估主会话且不打断工作？
- [ ] [pause-safely](releases/codex-noCloud/output/skills/poteto-mode/playbooks/pause-safely.md)　脱离 `poteto-mode` 后，能否独立完成安全暂停与交接？
- [ ] [swarm](releases/codex-noCloud/output/skills/swarm/SKILL.md)　分别验证并行委派、上下文隔离、结果回收与验收。哪些交给平台，哪些仍需 Skill？可先做依赖分析和原型验证

### 是否继续投入

- [ ] 根据 Phase 3 和 4 的实际结果作出决定，记录依据

| 判断 | 观察依据 |
| --- | --- |
| 是否减少用户介入 | 新会话少解释多少背景，Agent 能否独立推进并提供可信的验收证据 |
| 是否更容易维护 | 与现有 release 流程相比，修改并试用一种工作方法需要多少步骤和人工审查 |
| 是否值得推广 | 个人偏好能否稳定生效，离开 Orca 后核心方法能否使用，是否愿意在其他项目复用 |

若收益有限，保留已验证的 Skill 和 Context 改进，收缩 Bot 相关投入。以下阶段按实际收益推进

## Phase 5　提炼重构 Skill

从试点中反复出现的工作提炼候选 Skill，初期可放在 `.agents/skills/`

- [ ] P0　`analyze-dependencies` 区分说明性引用与实际依赖，评估替换或删除的影响
- [ ] P0　`review-prompt` 独立审查行为设计、冗余、遗漏与冲突
- [ ] P1　`generalize` 判断通用化是否值得，并改写已验证的部分
- [ ] P1　`create-bot` 总结实际验证过的 Bot 设计和创建方法
- [ ] P2　仅在有独立使用需求时，从 `generalize` 拆出 `assess-portability`

## Phase 6　分批重构与替换

按日常使用价值分批。设计合适且通用的直接吸收，只认同目标的重写，部分依赖平台的拆分。平台已支持的能力交给平台。删除前核对调用方，暂时无法判断的保留旧版

- [ ] 首批　根据 Phase 4 的结果选定范围，完成后立即试用，补上 PR 和使用反馈。后续每批在此追加一项

## Phase 7　创建 Secretary

- [ ] 在 myStack Bot 和至少另一个 Project Bot 投入实际使用后，按 Phase 2 的设计创建 Secretary，接入各项目的事项和偏好
- [ ] 用一次跨项目回顾验收。Secretary 应能汇总当前工作，指出等待用户决定或长期停滞的事项，帮助用户决定下一步
- [ ] 通过 Secretary 修改一条仅适用于部分项目的偏好，观察相关 Bot 和 Thread 如何采用这条偏好，以及其他项目是否保持原有行为
