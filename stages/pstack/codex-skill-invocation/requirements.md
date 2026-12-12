# Call pstack skills by name

Use `$skill-name` for calls in descriptions, skills, playbooks, agent instructions and examples. Take the name from the target `SKILL.md` frontmatter field `name`. For example, replace **sequence-verifiable-units** in a principle call with `$principle-sequence-verifiable-units`. Keep links to supporting files and built-in commands intact. Preserve examples explicitly about another host, such as `/pstack:poteto-mode` in Claude Code.

For each skill, set `disable-model-invocation: true` in the `SKILL.md` frontmatter and `policy.allow_implicit_invocation` to `false` in `agents/openai.yaml`. Create the YAML file if missing. Keep other fields unchanged except for skill calls in descriptions.

- End the configuration steps in `skills/setup-pstack/SKILL.md` with this instruction.

  > Append the line `Find skills in ~/.codex/skills/$skill-name` to `~/.codex/AGENTS.md`.

- In `skills/poteto-help/SKILL.md`, remove the automatic setup exception. List the four bundled Team Kit skills with the other included skills.
- In `skills/poteto-mode/SKILL.md`, drop the sibling path rule, the slash-only claim and the instruction to pass the path to `SKILL.md`. Keep the absolute path to `worker.md` in the kickoff.
- In `agents/poteto-agent.md`, replace the parent path and plugin search with a lookup through `~/.codex/AGENTS.md`. Read `$poteto-mode` in full before starting work.
