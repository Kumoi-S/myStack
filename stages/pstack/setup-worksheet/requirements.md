# Provide the pstack role table setup

The extract stage selects `sources/mine/setup-pstack-models/` into `skills/setup-pstack/`, sets the frontmatter `name` to `setup-pstack` and adds `disable-model-invocation: true`. The selected copy must keep the local skill's behavior and all content outside those frontmatter changes unchanged.

The local setup owns the user-level pstack model table in `$CODEX_HOME/AGENTS.md`. It must show the complete current table and available alternatives, accept the user's final edits directly, and write only after explicit confirmation. It must support changing models, changing any reasoning level by any number of levels, applying different changes to different roles, editing aliases, and preserving panel order and repeated seats.

It must not ask for or save a global budget. It must not recalculate a later proposal from a budget label. The saved table contains the explicit model and effort choices. `auto` and `inherit-parent` remain valid explicit choices and are changed only when the user asks.

Before writing, validate model and effort availability, panel seat counts, repeated entries, judge independence and the marked-block format. Preserve all bytes outside one well-formed `pstack-models` block, including RTK. Recheck the file immediately before writing, read the block back, and report any difference. Leave the file untouched on cancellation, invalid input, malformed markers, concurrent edits or missing confirmation.

The setup skill does not edit other skills, dispatch workers or run a release. It does not offer to create project verification skills. Those remain separate skills.

Have an independent verifier apply [verification.md](verification.md) as part of [role-models](../role-models/verification.md). Do not run setup against the user's profile during the build.
