# pstack 技能调用验收

- 技能调用使用 `$skill-name`，其中的名称与原目标 `SKILL.md` 的 YAML frontmatter 中的 `name` 一致。配套文件路径和 Codex 内置命令保留
- 每个技能的 `agents/openai.yaml` 中，`policy.allow_implicit_invocation` 为 `false`，其他 YAML 字段保留
- `skills/setup-pstack/SKILL.md` 规定配置完成后只向 `~/.codex/AGENTS.md` 添加 `Find skills in ~/.codex/skills/$skill-name` 一行
- `skills/poteto-mode/SKILL.md` 已移除旧的技能路径说明。`agents/poteto-agent.md` 要求开工前按 `~/.codex/AGENTS.md` 的提示找到并读取 `$poteto-mode`。`worker.md` 交接保留
- 文件执行位与输入一致
