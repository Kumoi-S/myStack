---
name: toggle-skill-invocation
description: 当用户要求开启或关闭指定技能的自动调用/模型发现时使用。
---

关闭自动调用/模型发现时，在目标技能的 `SKILL.md` frontmatter 中设置 `disable-model-invocation: true`，并在该技能的 `agents/openai.yaml` 中合并以下配置（文件缺失时创建）：

```yaml
policy:
  allow_implicit_invocation: false
```

重新开启时，将上述两个值分别改为 `false` 和 `true`。
