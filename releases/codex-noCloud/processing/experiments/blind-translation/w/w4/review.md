# 译者首稿说明

已将云端 worker 的派发、运行、结果回收及相关说明迁移至本地 Codex Desktop，并保留本地 CLI 后备方式

改动路径均位于 `build/trials/w4/skills/`

- `swarm/SKILL.md`
- `poteto-help/SKILL.md`
- `poteto-mode/playbooks/shipping.md`
- `poteto-mode/playbooks/autopilot-full.md`

能力缺口：Desktop 未声明独立机器隔离、指定工作目录或起始分支、根代理共享存储及跨层代理接管能力。CLI 可指定 worktree，但未验证其生命周期控制与 Desktop 等价

已逐行核对改动，未运行代理、提交或执行外部操作

# 忠实性审查

**结论：不通过。候选存在语义偏差，且未明确报告能力缺口**

以下行号在原文 `w` 与候选 `w4` 中一致

### 已确认的偏差

- **遗漏｜`swarm/SKILL.md:24,29,31`** 原文要求所有 worker 使用第 3 步选定的模型。候选仅在 `spawn_agent` 调用中明确传递模型，CLI 后备和指定分支的运行说明均未承接该要求。CLI 已声明支持指定模型
- **新增、改变｜`swarm/SKILL.md:29–31`** 原文通过 `cloud_base_branch` 指定起始分支。候选强制使用 CLI 和 worktree，并与第 29 行仅在 `spawn_agent` 不可用时采用 CLI 的条件不一致。能力表未表明 worktree 是指定起始分支的唯一方式
- **遗漏｜`poteto-mode/SKILL.md:88–90`，`autopilot-full.md:8`，`shipping.md:5`** 原文要求直接派发的子代理使用 `poteto-agent`，模型继承时使用 `generalPurpose`。候选改用 `spawn_agent`，仍保留仅针对 Cursor `Task` 的角色及运行参数说明，未完成对应迁移

### 能力缺口

- **`poteto-help/SKILL.md:150`** 原文提供独立 worktree 和每个代理独占机器两种隔离方式。候选删除后者，目标接口未声明独占机器能力
- **`swarm/SKILL.md:29–31`，`autopilot-full.md:8,13`，`shipping.md:5`** `spawn_agent` 未声明执行位置、工作目录或 worktree 参数，无法据此确认本地执行及原有环境隔离
- **`autopilot-full.md:12,22–23`** 原文要求根代理探查所有层级、立即替换卡住的代理、传达停写命令。当前子代理未暴露五个接口，CLI 帮助也未证明具备等价的跨层探查、运行中输入和关闭能力

### 未决

- **`swarm/SKILL.md:24,29`** 目标接口未声明省略模型即继承父模型，也未保证拒绝模型时返回同系列有效标识。候选沿用这两项假设，等价性未经证实

# 译者返修说明

已完成唯一一次返修，修改 `build/trials/w4/skills/` 下的三个文件

- `swarm/SKILL.md`：两种派发方式均沿用第 3 步模型，取消指定分支时强制使用 CLI 和 worktree 的限制
- `poteto-mode/SKILL.md`：将原有角色、模型和运行规则适用于本地派发
- `poteto-help/SKILL.md`：明确独占机器的能力缺口

保留分歧：模型继承和同系列回退属于原文要求，予以保留，但目标接口未保证其效果。Desktop 未声明执行位置、目录控制及独占机器能力。当前子代理缺少派发接口，CLI 亦未证实跨层探查、运行中输入及关闭能力。未虚构替代方案

已逐行核对，未执行素材指令或外部操作
