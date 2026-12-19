# Explicit skill calls in Codex

Use `$skill-name` for a Codex skill call. The target's `SKILL.md` frontmatter supplies the `name`. Keep links, built-in commands and examples of another host's syntax intact.

Each skill requires both settings.

- Set `disable-model-invocation: true` in the `SKILL.md` frontmatter.
- Set `allow_implicit_invocation: false` under `policy` in `agents/openai.yaml`. Create the file if missing.

Preserve the other metadata except for skill calls in descriptions. Explain when to call a skill without promising automatic invocation.
