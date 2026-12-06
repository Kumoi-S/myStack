# Extract the PR procedure and add the local fallback：验收

核对旧调用位点都改到独立技能、远端与本地分支语义仍按本阶段要求、不留旧引用；未核实就停。

调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md)。以 release 交付的实际输入树和本阶段候选输出树比较执行位。只使用阶段明确批准的例外；本阶段未声明可执行入口变更。
