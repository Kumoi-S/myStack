# Extract Matt Pocock skills：验收

核对选取清单、输出目录集合及文件内容与上述来源一致；缺项、同名冲突或复制失败就停。

调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md)。按固定上游提交的清单核实选择集合，对每个被选中的源 Skill 目录与候选输出同名目录分别做 `--exact`，而不是比较整个上游。
