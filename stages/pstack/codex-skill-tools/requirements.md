# Author skills and draw charts

Bundle Cursor's [create-skill](../../../sources/etc/create-skill/SKILL.md) as `skills/create-skill/SKILL.md`. The Codex Visualize plugin supplies `$visualize`.

| File under `skills/` | Current call | Codex call |
| --- | --- | --- |
| `poteto-mode/playbooks/authoring-a-skill.md` | Use the **create-skill** skill (Cursor's built-in for authoring SKILL.md files). | Use `$create-skill`. |
| `automate-me/SKILL.md` | `create-skill` | `$create-skill` |
| `ketchup/SKILL.md` | `/visualize` | `$visualize` |

In `create-skill`, keep the author's guidance and examples. Remove the Cursor branding and the warning about its internal directory. Ask when the user will call the skill. Show both settings below in the file layout, templates and complete example.

- Set `disable-model-invocation: true` in the generated `SKILL.md` frontmatter.
- Set `allow_implicit_invocation: false` under `policy` in the generated `agents/openai.yaml`. Preserve existing fields.

Apply the same settings to skills written by the authoring playbook, `automate-me`, `create-verification-skill` and `create-formal-verification-skill`. If the user asks for a personal mode on every turn, keep both settings and add an explicit call to the applicable `AGENTS.md`.

In `automate-me`, update the description, authoring steps and task-specific shortcut. Drop the Cursor attribution and the benchmark comparison. Keep the user's review of the draft.

In `ketchup`, keep Mermaid for relationships. Use `$visualize` for charts drawn from known values in the conversation.
