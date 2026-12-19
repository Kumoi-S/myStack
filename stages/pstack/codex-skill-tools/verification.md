# Authoring and chart criteria

- The bundled `$create-skill` comes from the Cursor snapshot. Its templates and complete example pair `disable-model-invocation: true` in `SKILL.md` with `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.
- The playbook and all `automate-me` authoring calls use `$create-skill`. The playbook still validates links. The user still reviews the personal mode. Only an explicit request adds an every-turn call.
- Both verification skill generators require the same two settings.
- Both chart references in `ketchup` use `$visualize` for known values. The reply still distinguishes captured screens from diagrams.
- All unrelated files and Git executable bits match the input.
