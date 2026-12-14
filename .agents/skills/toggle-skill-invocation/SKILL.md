---
name: toggle-skill-invocation
description: Use when the user asks to turn automatic invocation or model discovery on or off for a specific skill.
---

To disable automatic invocation and model discovery, set `disable-model-invocation: true` in the target skill's `SKILL.md` frontmatter. Merge the following setting into the skill's `agents/openai.yaml`, creating the file if needed.

```yaml
policy:
  allow_implicit_invocation: false
```

To re-enable automatic invocation and model discovery, set `disable-model-invocation` to `false` and `policy.allow_implicit_invocation` to `true`.
