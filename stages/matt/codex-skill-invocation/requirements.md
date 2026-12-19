# Call Matt skills by name

Use `$skill-name` for calls in descriptions, instructions and supporting documents. Take the name from the target `SKILL.md` frontmatter field `name`. Replace instructions to use the Skill tool, including calls selected at runtime in `handoff` and `wayfinder`. Keep examples of how other systems invoke skills in their own syntax. Keep links to supporting files and built-in commands intact.

For each skill, set `disable-model-invocation: true` in the `SKILL.md` frontmatter and `policy.allow_implicit_invocation` to `false` in `agents/openai.yaml`. Create the YAML file if missing. Keep other fields unchanged except for skill calls in descriptions.

Remove claims that Codex picks bundled skills automatically, including the recommendations in `ask-matt/SKILL.md`. Keep the guidance on when to call each skill.
