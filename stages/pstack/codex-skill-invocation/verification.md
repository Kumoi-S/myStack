# pstack invocation criteria

- Inventory the actual skills and calls independently. Include added skills, aliases, help examples and agent calls. Each Codex skill call uses `$` and the target skill's frontmatter `name`. File links and built-in commands still resolve as before.
- Each `SKILL.md` has `disable-model-invocation: true` in its frontmatter. Each `agents/openai.yaml` has `false` under `policy.allow_implicit_invocation`. Only skill calls change in descriptions. All remaining YAML fields and Git executable bits match the input.
- Setup adds no global skill search path. Help describes explicit setup and the bundled Team Kit skills.
- The parent passes the absolute path to its own `poteto-mode/SKILL.md`. The delegate reads that copy or requests the missing path before working. The kickoff still points to `worker.md`.
