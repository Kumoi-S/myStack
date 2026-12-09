# Codex heartbeat 验收

- 映射表中的定时复查使用绑定当前聊天的 heartbeat，不再引用 Cursor `/loop` 或不存在的 `/heartbeat` 命令。回合内的等待保持原样
- Shipping 每次查询的是同一份 PR 清单，只在这些 PR 都已合入 trunk 时停止；Stack 在当前 head 验收通过且 CI 通过时交还操作人，不合并
- Hillclimb 保留自己的结束条件；不交付 `make-bot-ui`，没有事件 watcher 或已删除 Skill 的帮助入口
- 保留文件的执行位不变
