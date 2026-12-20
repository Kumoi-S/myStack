# Check the pstack role table setup

Apply these checks as part of [role-models verification](../role-models/verification.md). Verify that the role-models input and result already contain the setup selected by `extract` from `sources/mine/setup-pstack-models/` at `skills/setup-pstack/`, with only `name` and `disable-model-invocation` adapted in its frontmatter. Record the input and result tree IDs and the files checked in the role-models verdict; `setup-worksheet` has no separate verdict.

| Case | Expected behavior |
| --- | --- |
| Load | Read the marked user-level `pstack-models` block, or show the local starting table when it is absent. Stop on malformed or duplicate markers. |
| Edit | Show the complete table and accept the user's requested model, effort, alias, whole-table or per-role edits directly. Different roles may receive different changes. |
| No budget | Ask no global budget question, save no budget label and recompute no choices on a later run. |
| Aliases | Treat `auto` and `inherit-parent` as valid explicit choices. Change them only on request and do not probe inheritance. |
| Validation | Check real model IDs and efforts, panel seats, repeated entries and judge independence. Do not silently switch provider or model family. |
| Save | Show the complete final table, wait for explicit confirmation, replace only one marked block, preserve all other bytes, read it back and compare the role lines. |
| Stop | Cancellation, silence, invalid choices, malformed markers, concurrent edits or missing confirmation leave the file untouched. |
| Scope | Do not edit individual skills, dispatch workers, run a release or offer to create project verification skills. |

Use a disposable profile for conversation tests. A preview does not establish live behavior or authorize a release.
