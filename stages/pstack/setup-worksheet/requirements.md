# Let users fill in one pstack worksheet

Replace the setup interview with one editable table and the available models. Keep the role format that existing callers read.

## Input and result

Take the `skills/setup-pstack/` directory from a tree that has passed `role-models`. Use the release's working directory for the result. This stage produces a replacement for that skill only. Keep the rest of the tree and all Git modes unchanged.

## Build

1. Run `uv run --locked python stages/pstack/setup-worksheet/render.py <input-skill> <new-skill>` from the repository root. Both paths name a `setup-pstack` directory. Use a new destination. The renderer takes the role file, model lookup and save format from the input. The [worksheet](worksheet.md) supplies the conversation and validation rules.
2. Compare both skill directories. Preserve the input header, explicit invocation policy, role names and save format. Stop if any other file needs migration. The new instructions supersede the old budget interview and the global skill lookup edit. Resolve sibling skills by path.
3. Hand the replacement and the input to an independent verifier. Once accepted, substitute the two files in a copy of the input tree before `codex-naming-map`. Give the naming reviewers that tree. The mapping still owns tool and path names.

For a local preview, use the setup directory of an existing Codex package as input. Keep this preview outside the release. A preview does not change the package or the user's settings.
