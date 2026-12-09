# Codex heartbeat

将跨回合的定时复查改为绑定当前聊天的 Codex heartbeat。原流程的开始和停止条件不变。回合内的等待不改，不适配事件唤醒

| 文件 | 原调用 | 替换为 |
| --- | --- | --- |
| `poteto-mode/playbooks/autopilot-full.md` | `/loop 1h` | 每小时 heartbeat |
| `poteto-mode/playbooks/autopilot-stack.md` | 每次 loop 调用都引用 Stack playbook | 每次 heartbeat 都引用 Stack playbook |
| `poteto-mode/playbooks/shipping.md` | 用 `/loop` 反复跑 `watch-pr --queued-stack`，等 `COMPLETE` | 每次 heartbeat 对原 PR 清单各查一次 `gh pr view --json state,baseRefName`。只有全部已合入 trunk 才停止；未合并关闭或查询失败不算完成 |
| `poteto-mode/playbooks/autonomous-run.md` | 事件 watcher；`/loop` 定时复查 | 只保留定时 heartbeat；满足本次任务的结束条件就停 |
| `poteto-mode/playbooks/hillclimb.md` | 无人值守时沿用 Autonomous run 的唤醒方式 | 无人值守时沿用其 heartbeat，不沿用其结束条件 |
| `poteto-mode/playbooks/bug-fix.md` | 用 `/loop` 跟进长时间的诊断 | 跨回合复查用 heartbeat |
| `poteto-mode/playbooks/visual-parity.md` | 每个组件用 `/loop` 跑到差异为零 | 跨回合复查用 heartbeat |
| `poteto-help/SKILL.md` | `/loop` 的说明和隔夜运行建议 | 说明如何在当前聊天设 heartbeat 和停止条件 |
| `poteto-help/references/prompting.md`、`poteto-help/references/recipes.md` | `/loop` 和 `/loop until done` 示例 | 用自然语言要求定时复查，并写明完成条件 |
| `make-bot-ui/`、`poteto-help/SKILL.md` | webhook 唤醒 Skill 和帮助入口 | 删除 |
