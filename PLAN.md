# myStack 重构计划

这份临时计划跟踪重构进度。设计取舍以 [DESIGN.md](DESIGN.md) 为准。完成一项就勾选并附上 PR、实验记录或验收结论。重构结束后移除本文件，长期有效的结论归入相应文档

**当前**　Phase 1 设计稿待审阅。下一步是验证 Orca 的实际行为，并行研究上游 Bot。完成 Phase 4 后再决定是否扩大投入

## Phase 0　结束旧实验

- [x] 关闭 [#42](https://github.com/Kumoi-S/myStack/pull/42) 和 [#43](https://github.com/Kumoi-S/myStack/pull/43)，不合并。保留实验分支，独立忠实性审查的设计可从 #43 回查
- [x] 通过 [#44](https://github.com/Kumoi-S/myStack/pull/44) 将[暂停语义 IR 的理由](releases/codex-noCloud/processing/experiments/README.md)合入 main，保留现有发行版

## Phase 1　明确设计方向

- [x] 在 [#45](https://github.com/Kumoi-S/myStack/pull/45) 起草 [DESIGN.md](DESIGN.md)，明确交互模型、Context 组装与隔离、组件设计原则和改进方向
- [ ] 审阅并合入设计稿。后续 Agent 应能据此解释哪些职责交给平台、哪些方法值得共享，以及与上游设计冲突时如何取舍

## Phase 2　验证 Orca 并研究上游

两项调研可并行。已有的 [Context 图和 Orca 源码引用](DESIGN.md#context-的组成与组装机制)是验证起点。记录版本、验证条件、观察结果和对 myStack 的影响，区分源码推断与实测结论

### Orca 行为验证

- [ ] 对照 Bot、Dispatched Thread 和 Standalone Thread 的实际 Context，核对指令优先级、Bot Home、`SOUL.md`、Memory 以及受派 Thread 继承的权限
- [ ] 验证 Skill 的发现、加载、更新和同名冲突处理
- [ ] 跟踪一项工作在 Items、Chats 和 Worker Work 中的记录与可见范围，验证新会话和 Standalone Thread 能接续哪些信息
- [ ] 试验 Bot 的创建、导入与更新，确认哪些定义会变化、已有记忆和事项能否保留

### 上游 Bot

- [ ] 以 `pstack-orca` 等项目为参考，比较 Dr Eggbot、Engineering Lead 和 Tinkabot 的职责、委派方式与平台依赖，写明取舍理由
- [ ] 记录来源、版本和许可范围。许可未明确前，不将上游原始配方纳入发行内容

### 调研后的仓库调整

- [ ] 等上述调研结论明确后，再编写 `README.md`、修订 `AGENTS.md`，按需调整 CI 规则。只把已验证且稳定的约束纳入自动检查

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

- [ ] 在 myStack Bot 和至少另一个 Project Bot 投入实际使用后，验证 Secretary 能在授权范围内按需查询各项目的 Items
- [ ] 用一次跨项目回顾验收。Secretary 应能汇总当前工作，指出等待用户决定或长期停滞的事项，帮助用户决定下一步
