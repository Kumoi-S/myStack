# 忠实翻译实验结果

两项实验中，两名终评者各自都选了**直接翻译加独立审查**。四份终稿都有确认的偏差。没有修改候选来消除这些问题，也没有将候选装入发行版

| 案例 | 直接翻译 | IR 辅助翻译 | 终评一确认偏差，直接 / IR | 终评二确认偏差，直接 / IR |
| --- | --- | --- | --- | --- |
| [codex-heartbeat](h/judgments.md) | [h7](h/h7/final.json) | [h2](h/h2/final.json) | 1 / 2 | 1 / 1，按后果选直接组 |
| [local-worker-fallback](w/judgments.md) | [w4](w/w4/final.json) | [w9](w/w9/final.json) | 2 / 3 | 1 / 2 |

每列是该评审独立归并的行为差异数。两个评审可能指出同一问题，不能相加。两组都经过一次忠实性审查和一次原译者返修。直接组没有中间语义分析，IR 组额外用了四个角色

## 两项实验各说明了什么

### 等 CI 时还能不能定时复查

[原文](../../local-pr-fallback/skills/poteto-mode/playbooks/autonomous-run.md#L6) 同时安排事件唤醒与长间隔兜底。两组都说明了事件唤醒不可用。直接组仍要求长间隔复查，IR 组只在无事件时要求建立心跳。这会让等待 CI 的任务失去可用的兜底

[直接组审查](h/h7/review.md) 发现 webhook 的限制没有披露，译者在帮助入口和技能内补了说明。终稿仍丢失了原文解释 `/loop` 归属的内容

[IR 组审查](h/h2/review.md) 识别出交叉引用引入的额外周期策略，译者去掉了这些引用。审查没有发现长间隔兜底被一起丢掉。[IR 与映射](h/analysis.md) 已将整个事件组合列为无法等价，未拆出可保留的兜底。两名终评者对明确要求暂停心跳是否构成新增语义意见不同

### 从指定分支启动本地 worker

[原文](../../codex-skill-invocation/skills/swarm/SKILL.md#L24) 给出了模型被拒后的处理和指定非默认分支的启动要求。两名评审都发现，IR 组指出了主接口没有选择分支的参数，却没有要求 CLI 后备路径从目标分支启动，也没有把模型被拒后的处理传递到 CLI。直接组保留了这两项，但把通用派发规则扩大到迁移范围外的任务

[直接组审查](w/w4/review.md) 质疑了强制使用 worktree 等新增要求。[IR 组审查](w/w9/review.md) 发现对一般委派的越界改动，译者恢复了无关规则。IR 组对目标能力缺口的披露更完整。评审对直接组是否缩小了故障假设有分歧，仅一名评审确认 IR 组还丢了 CLI 并行派发约束。见 [IR 与映射](w/analysis.md)

## 怎么理解这次结果

- 这轮支持继续使用独立的[忠实性审查](../../../../../sources/mine/review-translation-fidelity/SKILL.md)。它实际发现了原文未规定的附加策略，也有漏检。没有设置无审查对照，无法量化审查的净收益
- 两次都出现了同一类风险。某项能力不能完整映射时，译文还可能丢掉其中能执行的部分。下一轮值得单独测试把组合行为拆开记录的效果
- 每项每条路线只生成一次，评审使用独立上下文，未比较不同模型。盲法通过角色提示和匿名路径实现，未做文件系统隔离。试验比较的是这两条完整流程，不能证明 IR 普遍降低质量
- 这是文本语义评估。[H 能力表](h/capabilities.md)和 [W 能力表](w/capabilities.md)来自会话接口与本机帮助。W 的协调者接口说明由本次实验协调者提供。未运行真实调度、PR 队列或 CLI worker 生命周期测试

## 复核材料

[固定任务、角色和判定方法](protocol.md) 规定了两组相同的翻译目标、禁补 corner case、只报问题的审查和一次返修。各译者先交首稿，按原样收到独立审查意见，再自行决定修改。协调者只传递材料和封存输出。终评者每次只看原文、共同任务与能力、审查 Skill 和两个匿名终稿，第二位按反向顺序阅读

| 路线 | 首稿 | 忠实性审查与返修说明 | 冻结终稿 |
| --- | --- | --- | --- |
| H 直接 | [h7](h/h7/draft.json) | [记录](h/h7/review.md) | [h7](h/h7/final.json) |
| H IR | [h2](h/h2/draft.json) | [记录](h/h2/review.md) | [h2](h/h2/final.json) |
| W 直接 | [w4](w/w4/draft.json) | [记录](w/w4/review.md) | [w4](w/w4/final.json) |
| W IR | [w9](w/w9/draft.json) | [记录](w/w9/review.md) | [w9](w/w9/final.json) |

从仓库根目录运行。第一条回放八份文件树并核对冻结摘要，第二条对照原文查看终稿，第三条只看返修。可换成表中任一编号，查看首稿用 `--round draft --diff`

```sh
uv run --no-sync python releases/codex-noCloud/processing/experiments/blind-translation/replay.py
uv run --no-sync python releases/codex-noCloud/processing/experiments/blind-translation/replay.py h2 --diff
uv run --no-sync python releases/codex-noCloud/processing/experiments/blind-translation/replay.py w9 --revision
```

记录以固定 Git 树为输入，H 有 522 个文件，W 有 586 个文件。每处增量按原文起始行、替换行数和新行列表保存。回放校验相对路径与文件字节，不含权限位。译者与评审记录仅统一了空白和部分标点
