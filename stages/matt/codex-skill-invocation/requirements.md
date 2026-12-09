# 适配 Matt 在 Codex 中的技能调用

将 `SKILL.md` 和配套文档中的技能调用改为 `$skill-name`，名称取自被调用技能的 `SKILL.md` 中 YAML frontmatter 的 `name`。保留配套文件路径和 Codex 内置命令

为每个技能的 `agents/openai.yaml` 设置 `policy.allow_implicit_invocation: false`，保留其他 YAML 字段

删去 `ask-matt/SKILL.md` 中声称 `$ask-matt` 会自动调起的说明
