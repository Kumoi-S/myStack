# Matt Skill 的 Codex 调用适配

- 扫描每个 `SKILL.md`，在对应的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`。没有文件就新建；有文件就保留其他字段
- 套内引用统一写成 `$skill-name`，名称取自目标 Skill 的 `name`。普通文件链接不改。同名时以本套件的 Skill 为准
- 删除 `ask-matt` 对自动调用的承诺，保留它推荐 Skill 的说明
