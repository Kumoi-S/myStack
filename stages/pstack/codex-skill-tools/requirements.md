# Use Codex skills for authoring and charts

Use the `name` in each dependency's `SKILL.md` frontmatter. The authoring skill is [skill-creator](../../../sources/etc/skill-creator/SKILL.md). The Codex Visualize plugin supplies `visualize`.

| File under `skills/` | Current call | Codex call |
| --- | --- | --- |
| `poteto-mode/playbooks/authoring-a-skill.md` | Use the **create-skill** skill (Cursor's built-in for authoring SKILL.md files). | Use `$skill-creator`. |
| `automate-me/SKILL.md` | `create-skill` | `$skill-creator` |
| `ketchup/SKILL.md` | `/visualize` | `$visualize` |

In `automate-me`, update the description, authoring steps and task-specific shortcut. Drop the Cursor attribution and the comparison to a benchmark loop. Keep the user's review of the draft.

In `ketchup`, keep Mermaid for relationships. Use `$visualize` for charts drawn from known values in the conversation.
