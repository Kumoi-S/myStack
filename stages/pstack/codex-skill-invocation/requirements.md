# pstack Skill 显式调用（Codex）

复制 release 指定的输入树到中间产物目录。只改 Codex 交付的 Skill 调用方式，不改上游、模型配置、playbook 流程、定时等待或外部依赖的实现

- 遍历候选树的每个 `SKILL.md`，创建或更新同目录下的 `agents/openai.yaml`，使 `policy.allow_implicit_invocation: false`。保留已有 YAML 的其他字段；无效 YAML 报告并停下
- 套内按名称引用 Skill：`$<name>` 使用目标 Skill 的 frontmatter `name`。只替换指向 Skill 的引用，不改 playbook、脚本、素材或普通文档的路径。缺失、重名或外部 Skill 单独列出位置和目标，不猜名称、不把依赖写成已解决
- 更新 `setup-pstack`：以当前加载的 `setup-pstack/SKILL.md` 所在目录的父目录作为本次安装的 Skill 目录，确认其中存在 `poteto-mode/SKILL.md`。在 `${CODEX_HOME:-~/.codex}/AGENTS.md` 追加下方说明；若 `AGENTS.override.md` 会替代它，报告并停止此写入。路径无法确认时不写。用注释标记管理这一段，重复运行只更新这一段，其余内容不动。保留既有模型配置流程
- 更新 `poteto-mode`：删掉“Bundled skills live at …”及为查找 Skill 而传 `poteto-mode/SKILL.md` 绝对路径的要求；保留 subagent 必须读取 `worker.md` 的规则。同步改掉 `poteto-agent` 里仅为 Skill 查找保留的旧路径回退，不从旧 Cursor 缓存寻找本套 Skill

`setup-pstack` 写入以下内容，`<skills-dir>` 必须换成真实绝对路径。这段告诉 agent 去哪里找，不注册 Skill，也不把正文里的引用当作用户在输入框调用 Skill

```md
<!-- pstack:skills:start -->
pstack Skills live in `<skills-dir>`. When pstack references `$name`, use the matching Skill from this installation. If Codex does not resolve the reference, find its `SKILL.md` here and match the frontmatter name before following it.
<!-- pstack:skills:end -->
```
