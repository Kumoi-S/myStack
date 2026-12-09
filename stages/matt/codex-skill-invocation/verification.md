# Matt 技能调用验收

- 技能调用使用 `$skill-name`，其中的名称与原目标 `SKILL.md` 的 YAML frontmatter 中的 `name` 一致。配套文件路径和 Codex 内置命令保留
- 每个技能的 `agents/openai.yaml` 中，`policy.allow_implicit_invocation` 为 `false`，其他 YAML 字段保留
- `ask-matt/SKILL.md` 无声称 `$ask-matt` 会自动调起的说明
- 文件执行位与输入一致
