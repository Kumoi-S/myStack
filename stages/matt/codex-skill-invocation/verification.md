# Matt Skill 的 Codex 调用适配：验收

- 确认每个 Skill 的 `policy.allow_implicit_invocation` 都为 `false`，其余 YAML 字段不变。确认套内引用按名称找到对应 Skill
- 分别验证普通请求不会自动调用 Skill、用户输入 `$skill-name` 可以调用。调用 `$grill-with-docs` 时，核对实际读取的是 Matt 的 `grilling` 和 `domain-modeling`
- 调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) 核对脚本执行位
