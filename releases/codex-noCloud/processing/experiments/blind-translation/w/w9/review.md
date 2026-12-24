# 译者首稿说明

已完成本地 Codex Desktop 迁移，保留 `codex exec` 后备。仅修改 `build/trials/w9/` 下的 7 个文件

- `agents/poteto-agent.md`
- `skills/{swarm,poteto-help}/SKILL.md`
- `skills/poteto-mode/{SKILL,worker}.md`
- `skills/poteto-mode/playbooks/{autopilot-full,shipping}.md`

**能力缺口**：无法保证原角色预设、agent 模式、模型继承与报错候选、递归派发、执行位置、并发规模、非默认起始分支、独机隔离、定时心跳、跨层探查、根代理存储及即时停写。CLI 生命周期未验证

已静态核对改动，未执行素材指令、派发、调度、提交或联网

# 忠实性审查

**结论：不通过。** 存在范围外改动、语义变化及未报告的能力缺口。以下行号按原文 → 候选标注

### 确认偏差

- **范围外改动** `poteto-mode/SKILL.md:20,88–102 → 20,88–104`、`poteto-agent.md:10`、`poteto-help/SKILL.md:62`、`worker.md:3`。原文涉及所有 Task 调用、普通委派及用户自行创建的子代理。候选统一改为本地派发、`spawn_agent` 及其生命周期接口，影响不依赖云端的工作流
- **语义变化** `autopilot-full.md:12 → 12`。`Assume the VM dies` 改为 `Assume the local worker dies`，故障假设从执行环境消失缩小为代理终止，两者对本地状态存续的假设不同
- **语义变化** 同上。原文要求记录任何子代理的 ID，候选限定为 `spawn_agent` ID，未覆盖候选自己允许的 CLI 后备路径

### 能力缺口

- `swarm/SKILL.md:29–31`、`poteto-help/SKILL.md:150`、`poteto-mode/SKILL.md:90`。候选已指出执行位置、指定起始分支、独立机器及 agent mode 的限制。主协调接口未声明对应控制参数。CLI 支持指定目录和 worktree，但未证明等价于云端分支启动及独立机器
- `autopilot-full.md:12,22–23`。原文要求跨层记录、探查、替换代理及传达停写命令。当前子代理未暴露五个协调接口，CLI 也未验证这些生命周期能力。候选直接使用主协调接口，未报告该缺口

### 未确定

- `swarm/SKILL.md:24,29`、`poteto-mode/SKILL.md:88–98`。接口允许指定角色和模型，但未声明原角色可用、模型省略时继承父模型，或拒绝模型时返回同族候选。候选沿用这些假设，等价性未证实

# 译者返修说明

已完成唯一一次返修，并静态核对原文

- 恢复 `poteto-mode/SKILL.md` 的通用委派规则，Desktop 映射仅适用于原云端角色
- 恢复 `poteto-agent.md`、`worker.md` 和 `poteto-help/SKILL.md` 中范围外的原文
- 修正 `autopilot-full.md` 的执行环境丢失假设，恢复所有子代理的 ID 登记
- 调整 `swarm/SKILL.md` 的模型继承措辞

**保留分歧**：角色、模型继承及拒绝后的候选仍按原文保留，明确标注等价性未获保证。补记子代理缺少协调接口、跨层管理及即时停写无保证、CLI 生命周期未验证等缺口，未设计补偿方案
