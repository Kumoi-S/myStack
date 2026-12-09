# Matt Skill 显式调用（Codex）：验收

- 解析每个候选 Skill 的 YAML，确认全部关闭自动调用且其他字段未变。验证每个套内引用都指向预期 `name`；记录缺失、外部和动态引用，必需的引用不能无声跳过
- 在独立 Codex 会话分别验证：同类自然语言任务不隐式加载 Skill；用户用 `$skill-name` 可显式加载；执行 `$grill-with-docs` 时读到 Matt 套件的 `grilling` 和 `domain-modeling`，不误用个人 `grilling`。记录实际读取路径
- 询问该用什么 Skill 写 PR 时，`ask-matt` 只解释路线，不执行 `pr`
- 调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) 比对本阶段输入和候选输出的脚本执行位
