# pstack invocation criteria

- Each call uses `$` and the target skill's frontmatter `name`. File links and built-in commands still resolve as before.
- Each `SKILL.md` has `disable-model-invocation: true` in its frontmatter. Each `agents/openai.yaml` has `false` under `policy.allow_implicit_invocation`. Only skill calls change in descriptions. All remaining YAML fields and Git executable bits match the input.
- Setup adds only `Find skills in ~/.codex/skills/$skill-name` to `~/.codex/AGENTS.md`. Help describes explicit setup and the bundled Team Kit skills.
- The delegate can find and read `$poteto-mode` without a path from its parent. The kickoff still points to `worker.md`.
