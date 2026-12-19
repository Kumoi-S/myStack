# Extract pstack agents and skills：验收

- `agents/` 与上游一致；`skills/` 是 pstack 原有 Skill 和 `deslop`、`control-ui`、`control-cli`、`verify-this` 的完整目录，不含其他 Team Kit 文件
- `skills/setup-pstack/` comes from `sources/mine/setup-pstack-models/`, with only the target skill name and explicit-invocation policy adapted
- The selected setup is already in the extraction result. No later overlay or manual replacement is needed
- 文件内容和执行位与上游一致
