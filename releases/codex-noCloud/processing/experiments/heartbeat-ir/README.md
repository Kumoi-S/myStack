# 迁移调度指令时，语义 IR 帮了什么忙？

**这轮值得保留的是对停止条件和权限的审查。** 直接迁移和 IR 首稿都找到了没有写 `/loop` 的禁合并提示。两者的主要差异出现在如何等 CI，以及能否改变 watcher 的参数。现有 stage 在这两个问题上也做对了

选用 [codex-heartbeat 的真实输入](../../local-pr-fallback/)，共 522 个文件。只试一次从 Cursor 到本地 Codex Desktop 的调度迁移。[实验方案](protocol.md) 说明输入和分工。[最终增量](output/edits.json) 只用于回放，未替换当前发布内容

## 对照结果

用 [已有 stage](../../codex-heartbeat/) 的差异确定 14 个参考位置，包含 12 行修改或删除、1 个插入点和 1 个文件删除。位置统计不代表语义正确率

| 路线 | 参考位置 | 额外位置 | 观察 |
| --- | ---: | ---: | --- |
| Markdown 全文替换 `/loop` | 10/14 | 0 | 漏掉禁合并提示、共享规则、webhook 技能及帮助入口，仍承诺事件唤醒 |
| [直接迁移](direct.json) | 13/14 | 1 | 清理规则分散到手册中，改写 Hillclimb。新增 watcher 超时，丢失等事件的长间隔 |
| [IR 首稿](first.json) | 14/14 | 3 | 保留长间隔和原参数。多改了自主运行、hold 与离席说明，仍链接旧指南并保留应删除的内置命令行 |
| [IR 最终稿](output/edits.json) | 14/14 | 0 | 对照现有规范修订后命中全部位置，改动 10 个文件，移除 1 个文件，保留 5 个可执行文件及其模式 |

**最能说明问题的是合并队列。** 在[五道情景题](questions.md)里，31 已合并，42 还在队列中。各版本的读者都保留了 31、42 的原始顺序。直接迁移版的读者还加了短于心跳周期的 `--timeout`。[CLI](../../local-pr-fallback/skills/poteto-mode/scripts/watch-pr/cli.ts#L118) 默认禁用超时，[队列逻辑](../../local-pr-fallback/skills/poteto-mode/scripts/watch-pr/policy.ts#L805) 会在超时时以 5 退出。只改调度方式不应引入这个出口

[情景回答](answers.md) 还显示，直接迁移版的读者对 CI 采用普通固定间隔。现有 stage、IR 首稿和最终稿的读者均区分等事件的长间隔和无事件时的固定间隔。禁合并、最低尝试次数和两组件分别停止三题没有观察到实质差异

## 哪一步发现了问题

1. A 提取，B 审查，C 修订，D 独立阅读后比对。两名审查者复核通过。[12 组语义](ir.md) 和[审查记录](review.md) 保留了授权例外、进程终止与任务完成的区别
2. E 初稿把逐组件心跳合为一个总任务，还把事件分支的长周期改成普通周期。协调者对照原文指出问题，E 修正了[映射](mapping.md)。源语义通过审查后，映射仍可能出错
3. F 生成首稿后，协调者按已有要求收窄修改并清理旧帮助。独立验收者发现 [2179bb1](https://github.com/Kumoi-S/myStack/commit/2179bb1) 的共享指令只要求指明删除对象，执行责任不够明确。最终稿采用 stage 指定的两段原文，独立复核通过，脚本也逐字比较这两个文件

## 回放

在仓库根目录运行。脚本从 Git 对象读取固定输入和参照树，在内存应用增量，不修改工作树

```sh
uv run --no-sync python releases/codex-noCloud/processing/experiments/heartbeat-ir/replay.py
uv run --no-sync python releases/codex-noCloud/processing/experiments/heartbeat-ir/replay.py --diff ir
uv run --no-sync python releases/codex-noCloud/processing/experiments/heartbeat-ir/replay.py --probe first
```

`--diff` 支持 `literal`、`direct`、`stage`、`first`、`ir`。`--probe` 支持后四者，打印问题和手册节选。增量每项为路径、输入行号、唯一锚点和替换文字。`*` 搭配空替换删除整行，行号 0 指删除整个文件

## 限制和下一轮

- 直接迁移用一个生成者，IR 路线用 A 至 F 六个角色，另有协调者和独立验收。协调者提前知道参照答案，指定了共享规则位置并参与纠错。首稿有参考信息，最终稿经过对照修订。无法据此分离 IR、额外提示与审查的贡献
- 回放检查位置、模式、文本特征和两处固定措辞。每版情景题只由一位独立读者作答。没有重新启动桌面心跳、运行真实 PR 队列或验证并发心跳。[历史桌面测试](../../verification/codex-heartbeat/desktop.md) 只证明当时的同线程续跑、读取新状态和删除
- 暂不把六个角色做成固定 stage。下一轮用 `local-worker-fallback`，给两组相同的能力资料和复核预算，封存参考答案后再生成。只记录存在分歧的条件、证据与处置，观察能否用更少的审查得到同样的结果
