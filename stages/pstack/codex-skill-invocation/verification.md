# pstack Skill 的 Codex 调用适配：验收

- 确认每个 Skill 的 `policy.allow_implicit_invocation` 都为 `false`，其余 YAML 字段不变。确认套内引用按名称找到对应 Skill
- 验证 `setup-pstack` 连续运行两次，`AGENTS.md` 只留一条正确的路径说明。新开 Codex 会话，分别验证普通请求不会自动调用、用户可以显式调用、套内引用读到本次安装的 Skill
- 调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) 核对脚本执行位
