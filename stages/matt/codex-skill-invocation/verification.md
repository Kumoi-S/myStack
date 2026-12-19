# Matt invocation criteria

- Inventory the actual skills and calls independently. Trace a runtime choice from the router through handoff. Each Codex skill call uses `$` and the target skill's frontmatter `name`. File links and built-in commands still resolve as before.
- Each `SKILL.md` has `disable-model-invocation: true` in its frontmatter. Each `agents/openai.yaml` has `false` under `policy.allow_implicit_invocation`. Only skill calls change in descriptions. All remaining YAML fields and Git executable bits match the input.
- Recommendations agree with explicit invocation. Descriptions of other systems retain their original meaning.
