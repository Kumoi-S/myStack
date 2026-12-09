# 适配 Matt 在 Codex 中的技能调用

将 `SKILL.md` 和配套文档中的技能调用统一为 `$skill-name`，名字取自目标技能的 `name`。保留普通文件链接和 Codex 内置命令

在每个技能的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`，保留其余配置。文件缺失时创建

删掉 `$ask-matt` 中声称会自动调起的说明
