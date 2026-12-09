# Matt 技能调用验收

- 技能调用使用 `$skill-name`，指向原技能。普通文件链接和 Codex 内置命令保留
- 每个技能的 `agents/openai.yaml` 中，`policy.allow_implicit_invocation` 为 `false`，其余配置保留
- `$ask-matt` 的说明没有自动调起的承诺
- 文件执行位与输入一致
