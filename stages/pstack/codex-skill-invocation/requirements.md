# pstack Skill 的 Codex 调用适配

- 扫描每个 `SKILL.md`，在对应的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`。没有文件就新建；有文件就保留其他字段
- 套内引用统一写成 `$skill-name`，名称取自目标 Skill 的 `name`。普通文件链接不改。同名时以本套件的 Skill 为准
- 修改 `setup-pstack`：在 Codex 的 `AGENTS.md` 末尾添加一行：「pstack 的 Skill 在 `<绝对路径>`；按 `SKILL.md` 的 `name` 查找 `$skill-name`」。路径取实际安装位置。再次运行只更新这一行，模型配置照旧
- 删除 `poteto-mode` 中重复的 Skill 查找说明，以及 `poteto-agent` 从 Cursor 缓存找 Skill 的回退。子 agent 读取 `worker.md` 的规则不变
