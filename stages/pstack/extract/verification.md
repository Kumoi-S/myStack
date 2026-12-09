# Extract pstack agents and skills：验收

- 从 release 固定的同一次上游检出重建选取清单：pstack 的完整 `agents/`、`skills/`，加上 Cursor Team Kit 的 `deslop`、`control-ui`、`control-cli`、`verify-this`。缺目录、同名冲突或复制失败就停
- 用清单核对输出的相对路径和文件内容，不应有其他 Team Kit 文件。四个 Skill 保持各自名称和完整目录，`verify-this` 不设为必跑步骤
- 调用 [`check-authority`](../../../.agents/skills/check-authority/SKILL.md)。用 `--exact` 分别比对上游 `agents/` 和候选 `agents/`，以及合并四个 Skill 后的预期 `skills/` 和候选 `skills/`，核对执行位未改变
