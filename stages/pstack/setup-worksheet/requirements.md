# Adapt setup for Codex

Use this step inside [role-models](../role-models/requirements.md). The input is `skills/setup-pstack/` from the tree with local workers. The result replaces that skill in the role-models tree.

Omit upstream steps 7 and 8 because setup configures models globally, while verification skills belong to individual projects.

1. From the repository root, run `uv run --locked python stages/pstack/setup-worksheet/render.py <input-skill> <new-skill>`. Use a new destination. The renderer keeps the header, adapter and invocation policy. It uses [the setup instructions](worksheet.md) for steps 1 through 6.
2. Compare both directories. Check the nine defaults, the one-question turns and the marked block in the user's global `AGENTS.md`. Keep the original caller name for the naming stage. Do not add a skill search path.
3. Have an independent verifier apply [the setup checks](verification.md). Replace the working copy only after it passes. Preserve Git modes. Return to the caller updates in role-models.

For a preview, render an existing Codex package into a separate directory outside the release. The renderer never runs setup or writes user settings.
