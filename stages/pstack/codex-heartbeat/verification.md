# Codex heartbeat：验收

- 对照输入树和映射表，核对所有跨回合定时调用都有去向；现有回合内等待、普通示例中的 webhook 和代码中的 loop import 不误改。候选没有 `make-bot-ui` 入口、运行时事件 watcher 或伪造的 `/heartbeat` 命令
- 在支持定时任务的 Codex 桌面端用模拟 PR 验证：先结束当前回合；第一次 heartbeat 回到同一聊天、看到条件未满足并继续等待；下一次看到当前 head 已验收且 CI 绿，按 Stack playbook 交还操作人、停止后续调度、不合并。不在真实 PR 上触发
- 核对每个 playbook 的停止条件、复查对象和间隔，尤其 Hillclimb 不继承 Autonomous run 的停止条件。没有同一聊天的实跑证据就报告未验证
- 调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) 核对脚本执行位；删除的 `make-bot-ui` 路径需记录为阶段批准的移除
