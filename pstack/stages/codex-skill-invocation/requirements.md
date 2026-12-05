# Add Codex explicit-invocation metadata

复制 release 指定的 agent/skill 树到本阶段的 `output/`。逐个检查 `SKILL.md` 的 frontmatter。含 `disable-model-invocation: true` 且缺少 `agents/openai.yaml` 的 skill，在其目录下创建该文件，内容如下。保留已有的 `agents/openai.yaml`。

```yaml
policy:
  allow_implicit_invocation: false
```

## Check

核对符合条件的 SKILL.md 都有对应元数据，并确认已有 YAML 及无关文件未改变；任何例外先报告、不要静默跳过。
