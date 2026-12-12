### Authoring or modifying a skill

**You own the skill's voice.**

1. Use `$create-skill`.
2. Set `disable-model-invocation: true` in the `SKILL.md` frontmatter.
3. Set `allow_implicit_invocation: false` under `policy` in `agents/openai.yaml`. Preserve all other fields in both files.
4. Check the frontmatter for `name` and `description`. Verify that referenced files exist and cross-skill links resolve.
5. Test cases if structural. Skip if subjective.
6. Run the **open-a-pr** skill.

When in doubt, delete. Keep only prose that changes a decision. Tell it to do the thing and skip the reason. Explain only when the rule is confusing without one. Match tone to scope. Point at structural sources (types, READMEs, config) per the **encode-lessons-in-structure** principle skill. Delegate to other skills by path. Don't restate. A workflow you keep hitting but isn't captured → propose a new skill.

**Reply:** summary of the skill, key design decisions, validation notes.
