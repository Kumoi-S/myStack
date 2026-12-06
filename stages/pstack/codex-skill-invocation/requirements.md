# Add Codex explicit-invocation metadata

复制 release 指定的 agent/skill 树到 release 指定的中间产物目录。逐个检查 `SKILL.md` 的 frontmatter。含 `disable-model-invocation: true` 且缺少 `agents/openai.yaml` 的 skill，在其目录下创建该文件，内容如下。保留已有的 `agents/openai.yaml`。

```yaml
policy:
  allow_implicit_invocation: false
```
