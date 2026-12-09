# pstack 技能调用验收

- 技能调用使用 `$skill-name`，指向原技能。普通文件链接和 Codex 内置命令保留
- 每个技能的 `agents/openai.yaml` 中，`policy.allow_implicit_invocation` 为 `false`，其余配置保留
- `$setup-pstack` 的查找提示只写入用户级 `AGENTS.md`，指向实际安装目录，同一提示只保留一条，原有内容保留
- `$poteto-mode` 无重复查找提示。`poteto-agent` 按用户级提示找到并先读 `$poteto-mode`，`worker.md` 交接保留
- 文件执行位与输入一致
