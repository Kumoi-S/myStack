# pstack 云端 worker 改本地：验收

独立比较 release 指定的输入树和候选输出树。核对每个旧调用位点的去向：没有可执行的云端派发、云端分支参数或必须访问云端 session 的恢复入口；不接受只删调用或把独立 worker 降为负责人自己执行。只改本阶段涉及的内容；命名映射、定时任务和事件唤醒保持原样

在临时 Git 仓库验证候选树中的本地执行路径，不操作真实 PR。将命令、用到的 SHA、worker 结果和阻塞项写入 release 指定的验收目录

- 并行跑两个 worker，一个读取指定的非默认 SHA，一个写独立 worktree。核对分别回报正确的 SHA，写入不影响原工作树，负责人能按 worker 找到结果；让一个必需 worker 失败，确认不会把缺失结果当成通过
- 核对 `autopilot-full` 的 owner 可从记录接手，owner 的结果不能充当 verifier 结论；用未参与实现的本地 verifier 比较 parent 和 head，检查无验收结论时不会进入合并。PR 与 CI 的外部操作只用测试替身或计划检查
- 不能实际启动本地 Codex，或必需的 CLI/UI 验证未跑通，就报告未验证并停止；静态检查不是运行通过

调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) 对比输入树和候选树的执行位。本阶段不改变可执行入口
