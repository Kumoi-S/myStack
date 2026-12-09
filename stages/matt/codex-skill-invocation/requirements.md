# Matt Skill 显式调用（Codex）

从 release 指定的、通过路径约定阶段验收的 Skill 树复制到候选目录。只适配 Skill 调用，不借此修改上游或补齐 Codex agent 子目录

- 遍历候选树的每个 `SKILL.md`，在同目录 `agents/openai.yaml` 设 `policy.allow_implicit_invocation: false`。文件不存在就新建；已有文件保留其他字段，无效 YAML 报告并停下
- 套内按目标 frontmatter 的 `name` 写 `$<name>`。原文让 agent 主动读取的，仍明确要求读取；仅供查阅的，不改成执行。修正仍承诺自动调用的说明（例如 `ask-matt`），但保留它的推荐和解释功能
- 不新增全局 `AGENTS.md` 条目。实际安装须使目标 Skill 可被 Codex 发现；正文里的引用无法直接解析时，在该套件的安装中按名称核对 `SKILL.md`。涉及同名时确认目标文件，不跨套件猜选。外部、动态或未解析引用单独记录，不将 playbook、素材和普通文件链接改成 Skill 调用
