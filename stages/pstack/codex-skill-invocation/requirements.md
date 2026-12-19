# Call pstack skills by name

Use `$skill-name` for calls in descriptions, skills, playbooks, agent instructions and examples. Take the name from the target `SKILL.md` frontmatter field `name`. For example, replace **sequence-verifiable-units** in a principle call with `$principle-sequence-verifiable-units`. Keep links to supporting files and built-in commands intact. Preserve examples explicitly about another host, such as `/pstack:poteto-mode` in Claude Code.

For each skill, set `disable-model-invocation: true` in the `SKILL.md` frontmatter and `policy.allow_implicit_invocation` to `false` in `agents/openai.yaml`. Create the YAML file if missing. Keep other fields unchanged except for skill calls in descriptions.

- In `skills/poteto-help/SKILL.md`, remove the automatic setup exception. List the four bundled Team Kit skills with the other included skills.
- In `skills/poteto-mode/SKILL.md`, drop the sibling path rule and the slash-only claim. Keep passing the absolute path to the active `poteto-mode/SKILL.md` to each delegate and the path to `worker.md` in the kickoff.
- In `agents/poteto-agent.md`, keep the parent's path and remove the Cursor plugin search. Read `$poteto-mode` in full before starting work. If the path is missing or unreadable, ask the parent for it. Do not add a global skill search path during setup.
