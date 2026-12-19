# Normalize pstack agent work paths：验收

Verify each changed reader, writer and pointer together against the release input. Keep unrelated content unchanged. Stop if a declared path is inconsistent or unverified.

调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md)。以 release 交付的实际输入树和本阶段候选输出树比较执行位。只使用阶段明确批准的例外；本阶段未声明可执行入口变更。
