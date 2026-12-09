# 适配 pstack 在 Codex 中的技能调用

将 `SKILL.md`、agent 和配套文档中的技能调用统一为 `$skill-name`，名字取自目标技能的 `name`。保留普通文件链接和 Codex 内置命令

在每个技能的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`，保留其余配置。文件缺失时创建

让 `$setup-pstack` 在配置完成后，将以下提示追加到用户级 `$CODEX_HOME/AGENTS.md`（默认 `~/.codex/AGENTS.md`）

> Find skills in `~/.codex/skills/$skill-name`

使用非默认安装目录时，将提示里的 `~/.codex/skills/` 换成实际目录。缺少 `AGENTS.md` 时创建，已有该提示时就地更新

删掉 `$poteto-mode` 中重复的技能查找提示和传递其绝对路径的要求。`poteto-agent` 按用户级 `AGENTS.md` 找到并先读 `$poteto-mode`，保留 `worker.md` 交接
