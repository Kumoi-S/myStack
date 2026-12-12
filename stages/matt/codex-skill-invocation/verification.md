# Matt invocation criteria

- Each call uses `$` and the target skill's frontmatter `name`. File links and built-in commands still resolve as before.
- Every skill has `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. All other YAML fields and Git executable bits match the input.
- Recommendations agree with explicit invocation. Descriptions of other systems retain their original meaning.
