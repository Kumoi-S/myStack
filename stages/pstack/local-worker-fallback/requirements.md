# pstack 云端 worker 改本地

输入和中间产物目录由 release 指定。复制输入的 agent/skill 树，在候选树中改写依赖云端 worker 的派发、隔离和交接；不要修改输入树、上游或其他阶段。本阶段不做通用的 Codex 命名映射，也不实现定时任务或事件唤醒

## 本地 worker 约定

- 在同一台电脑上用本地 Codex CLI 派发独立会话，不传 `--remote`，不创建云端任务。用 `codex exec -C <worktree> --sandbox <read-only|workspace-write> --json -` 从标准输入传任务说明，保留完成事件与退出状态。派发前确认 CLI 可运行、所需的模型和权限可用；无法满足就报告阻塞，不退回云端，也不把负责人自己执行算作独立验收
- 每次派发给出任务范围、输入提交 SHA、工作目录、预期结果和验收方式。只读检查可以共享一份固定 SHA 的检出；会改文件、构建或启动服务的 worker 各用独立 worktree、产物目录和互不冲突的端口。读写权限按任务给，不关闭沙箱。若要使用未提交内容，先明确如何交给 worker，不假定它会继承当前工作树
- 负责人记录 worker 对应的会话 ID、worktree、起始 SHA、退出状态与结果路径，收齐证据再汇总。重试前先确认旧 worker 已停止，不让两个 worker 同时写同一分支。接手时从该任务记录恢复；工作树不可用时从记录的提交重新检出，不自动声称已恢复未提交改动

## 改写范围

| 输入树中的位置 | 要保留的行为 |
| --- | --- |
| `skills/swarm/SKILL.md` | 按原分片或竞赛方式并行启动本地 worker。用明确的提交 SHA 代替 `cloud_base_branch`，保留任务、模型选择、结果汇总、失败和缺片处理的语义 |
| `skills/poteto-mode/playbooks/autopilot-full.md` | 一个 PR 对应一个本地 owner 和自己的分支、worktree。保留接手记录、独立验收、PR/CI 和合并门；不改 `/loop` 或持续观察的触发方式 |
| `skills/poteto-mode/playbooks/shipping.md` | 一个 PR 对应一个未参与实现的本地 verifier，明确检出 parent 和 head，保留真实使用路径的检查、结论及原有合并门。缺 UI/CLI 验证环境就报告阻塞，不能用 CI 代替 |
| `skills/poteto-mode/playbooks/session-pickup.md`、`skills/poteto-help/SKILL.md` | 用同一项目的本地 worker 记录替代云端恢复入口；帮助文字与实际本地行为一致 |

扫描实际输入树的其他云端 worker 调用和引用。发现表外调用，记录位置、用途和本地替代；无法确认用途就停。保留与执行位置无关的规则，不顺手改模型名、Skill 名称、PR 流程或唤醒机制
