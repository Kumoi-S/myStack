# Extract pstack agents and skills：验收

核对输出的相对路径、文件内容和模式与所选上游目录一致；缺目录或复制失败就停。

调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md)。取 release 固定的上游提交，把选中的 `agents/`、`skills/` 分别与候选输出的同名子树用 `--exact` 对比。确认没有额外的输出目录。
