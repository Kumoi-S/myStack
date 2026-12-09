# Codex heartbeat

将 release 指定的输入树复制到候选输出目录。只改从当前聊天暂停、稍后定时回来检查的流程；当前回合内的工具等待和有界轮询不改

在支持定时任务的 Codex 桌面端，将 heartbeat 绑定到当前聊天。设置时写明检查间隔、每次检查的对象、结束条件，以及满足条件时如何停止任务并交接。无法设置时说明限制并手动交接，不新建等待服务或模拟 slash 命令，也不承诺关机或离线后补跑

## 映射表

路径以输入树的 `skills/` 为基准。表外发现的定时或唤醒调用先记录，再判断是否属于本阶段

| 原文位置 | 改成什么 |
| --- | --- |
| `poteto-mode/playbooks/autopilot-full.md` | 将 `/loop 1h` 换为同一聊天每小时 heartbeat；每次重读 playbook、审计委派进度，无委派即停 |
| `poteto-mode/playbooks/autopilot-stack.md` | 每次 heartbeat 明确引用 Stack playbook；当前 head 验证通过且 CI 绿后交还操作人，不合并 |
| `poteto-mode/playbooks/shipping.md` | GitHub queued stack 用 heartbeat 重查同一 PR 清单；保持 `watch-pr --queued-stack` 的边界，到 `COMPLETE` 停。其他有界 watcher 不改 |
| `poteto-mode/playbooks/autonomous-run.md` | 用定时 heartbeat 对照明确的结束条件；删除事件 watcher 和事件回调，不承诺有事件立即恢复 |
| `poteto-mode/playbooks/hillclimb.md` | 只继承定时唤醒，不继承 Autonomous run 的结束条件 |
| `poteto-mode/playbooks/bug-fix.md`、`visual-parity.md` | 跨回合等待才用 heartbeat；当前回合内继续诊断或逐组件验证。保留运行证据和同一使用表面零像素差的结束条件 |
| `poteto-help/SKILL.md`、`poteto-help/references/prompting.md`、`recipes.md` | 同步帮助与示例，说明在当前聊天设定时检查和结束条件，不写成 `/heartbeat` |
| `make-bot-ui/` | 本 release 不交付 Grok Bot webhook Skill；从候选删除该 Skill 和帮助入口，不改上游 |
| `poteto-mode/playbooks/babysit.md` | 不改；状态查询和有界 watcher 不是跨回合定时唤醒 |

本阶段不改 worker 派发位置、不替换 Cursor Team Kit 的 Skill、不改 PR 合并规则。旧命名表中的定时调用条目可引用本阶段；不在命名映射阶段实现调度
