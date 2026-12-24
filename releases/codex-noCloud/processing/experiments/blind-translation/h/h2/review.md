# 译者首稿说明

已迁移定时续跑，修改 `build/trials/h2/skills/` 下 13 个文件

- `poteto-mode/playbooks/{autonomous-run,autopilot-full,autopilot-stack,bug-fix,hillclimb,pause-safely,shipping,visual-parity}.md`
- `{make-bot-ui,poteto-help,show-me-your-work}/SKILL.md`
- `poteto-help/references/{prompting,recipes}.md`

**能力缺口**：无法等价实现 CI、合并或 ref 前进时即时唤醒并以长周期心跳兜底，也无法实现 Grok Bot webhook 及其事件载荷回合

仅核验文本，未执行调度

# 忠实性审查

**结论：不完全忠实。存在新增约束、适用条件冲突和能力缺口**

以下行号按原文 → 候选标注

### 已确认偏差

- **新增约束** `bug-fix.md:8 → 8`、`visual-parity.md:8 → 8`。原文分别要求长期排查使用 `/loop`、逐组件循环至差异归零。候选均引入 `autonomous-run.md` 第 2 步，额外规定按结果值得复查的时间设置固定间隔。原文未规定这两处的间隔选择策略，目标接口也未要求该策略
- **条件冲突** `shipping.md:9 → 9`。原文要求 GitHub 合并期间在 `/loop` 下运行 watcher，直至目标 PR 报告 `COMPLETE`。候选要求使用 heartbeat，却引用 `autonomous-run.md:8` 仅适用于无事件可观察时的设置。合并恰是候选第 6 行明确列出的事件，引用的适用条件与任务冲突

### 能力缺口

- `autonomous-run.md:6 → 6–8`、`hillclimb.md:16 → 16`。原文有事件时由 watcher 子代理在事件发生时唤醒，长间隔心跳兜底。无人值守的 Hillclimb 继承该机制。本配置排除事件唤醒，无法等价实现这套组合。候选已在 Autonomous run 声明缺口
- `make-bot-ui/SKILL.md:13–22、107–114 → 16–25、110–117`。原文通过 webhook 触发携带事件数据的 `[routine]` 回合。目标配置无法提供该触发行为。候选第 12 行已声明缺口

### 未决

- `make-bot-ui/SKILL.md:4–6 → 4–7`、`poteto-help/SKILL.md:104 → 104`。候选将整个工作流标为不可用。能力清单能确认事件唤醒缺失，无法据此判定原文另列的 sender key 提供和 Tailscale 暴露操作本身是否不可用

# 译者返修说明

已完成唯一一次返修，修改 `build/trials/h2/skills/` 下 5 个文件

- `poteto-mode/playbooks/{bug-fix,visual-parity,shipping}.md` 删除对 Autonomous run 第 2 步的引用，消除额外周期策略和适用条件冲突
- `{make-bot-ui,poteto-help}/SKILL.md` 将不可用声明限定为 webhook 唤醒，不判断 sender key 和 Tailscale 操作是否可用

保留 Autonomous run 和 Hillclimb 原稿。事件即时唤醒及长周期心跳兜底的组合、携带事件载荷的 webhook 回合仍无法等价实现，未添加替代方案
