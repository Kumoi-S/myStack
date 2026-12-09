# 适配 pstack 在 Codex 中的技能调用

将 `SKILL.md`、agent 文档和配套文档中的技能调用改为 `$skill-name`，名称取自被调用技能的 `SKILL.md` 中 YAML frontmatter 的 `name`。保留配套文件路径和 Codex 内置命令

为每个技能的 `agents/openai.yaml` 设置 `policy.allow_implicit_invocation: false`，保留其他 YAML 字段

在 `skills/setup-pstack/SKILL.md` 的配置步骤末尾加入这条指令

> Append the line `Find skills in ~/.codex/skills/$skill-name` to `~/.codex/AGENTS.md`.

删掉 `skills/poteto-mode/SKILL.md` 中关于兄弟技能相对路径和传递 `poteto-mode` 绝对路径的说明。修改 `agents/poteto-agent.md`，让 `poteto-agent` 在开工前按 `~/.codex/AGENTS.md` 的提示找到并读取 `$poteto-mode`。保留 `worker.md` 交接
