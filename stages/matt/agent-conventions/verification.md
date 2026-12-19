# Normalize Matt skill work paths：验收

Verify changed readers, writers and pointers against the actual input and keep unrelated files unchanged. If an output is missing or a changed reference cannot be verified, stop.

调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md)。以 release 交付的实际输入树和本阶段候选输出树比较执行位。只使用阶段明确批准的例外；本阶段未声明可执行入口变更。
