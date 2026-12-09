# Matt 技能调用验收

- 逐个核对 `SKILL.md` 和它的 `agents/openai.yaml`。每个技能的 `policy.allow_implicit_invocation` 都是 `false`，既有的其他配置保留
- 对照改动前的调用检查 `$skill-name` 是否仍指向原技能。检查 `SKILL.md` 和配套文档中的旧技能调用是否已替换，以及普通文件的链接和 Codex 自带的斜杠命令是否保留。检查 `$ask-matt` 的说明是否还声称会自动调起
- 在 Codex 中验证普通请求不会自动调起技能，显式 `$skill-name` 可以调起，从套内发出的技能引用能找到正确的 `SKILL.md`
- 用 `$check-authority` 比较改动前后的 Git 树，执行位应相同

记录检查的技能数、改写的调用和对应技能名，以及未通过的文件和原因
