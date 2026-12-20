---
name: optimize-repo
description: Diagnose and improve this repository's release workflow by tracing issues to orchestration, stages, acceptance, or verification. Use when auditing or optimizing repository requirements, release orchestration, stages, or acceptance checks.
disable-model-invocation: true
---

# 优化 this repo

先定位问题：是orchestration，还是stages，还是一些“不应该明确交代，模型自己应该做好的事情，却没有做好”（这是验收问题），还是验收写了，但是模型校验都无法正确校验

汇报有什么问题，根源在哪里，能用图说明的，就不要用文字说明

除非明确要求，`release/processing/` 和  `release/output/` 不在优化范围内

- orchestration是单向控制，即它可以控制stages，但是stages不能控制除了当前stage以外的任何其他stage或orchestration
- orchestration只负责调度各个fresh subagents分别处理各个stage，stages只负责自己内部的东西，它可以为了自己的处理而要求输入满足要求，但是不能窃取其他stages的责任和权利
- 只有requirements和orchestration以及这两个旁边的对应验收是事实，其他所有脚本都是临时的，每次重新跑release之前，应该先清除所有临时产物（无论是产出的skill还是脚本，或者其他东西），再开始release

## 工作流程

1. 读取 `AGENTS.md`、目标 release 的 `orchestration.md`、相关 stage 的 `requirements.md` 和相邻验收文件。仓库实际的 `releases/<name>/processing/` 与 `releases/<name>/output/` 也按上述排除规则处理
2. 先画出控制关系，再复现问题。区分调度关系、stage 内部责任和验收路径
3. 为每个问题标注一个主要根因。多个根因分别记录，不用一个笼统修复掩盖它们
4. 先汇报问题、证据、根因和最小修改，再按用户授权修改
5. 只修改事实来源及其必要的相邻验收。临时脚本和临时产物不作为规范补丁
6. 修改后运行对应验收。若验收无法观察或判断 requirements 已写明的行为，将问题归为校验问题并说明缺失的观察路径
7. 重新运行 release 前，清除上一次留下的临时产物，再从干净输入开始

```mermaid
flowchart TD
    P[观察到的问题] --> D{定位根因}
    D --> O[orchestration]
    D --> S[stages]
    D --> A[验收问题]
    D --> V[校验问题]
    O -->|调度 fresh subagents| S1[stage 1]
    O -->|调度 fresh subagents| S2[stage 2]
    S1 --> I1[只处理 stage 1 内部]
    S2 --> I2[只处理 stage 2 内部]
    S1 -.禁止控制.-> S2
    S2 -.禁止控制.-> O
```

## 汇报格式

- 用一张 Mermaid 图表示相关控制或验收路径
- 列出每个问题的现象、证据、根因和最小修改
- 指明对应的 requirements、orchestration 或验收文件
- 给出验收命令和实际结果。没有运行的检查不要写成通过
