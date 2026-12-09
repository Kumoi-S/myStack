# Extract pstack agents and skills

Replace the intermediate output directory specified by the release with the complete `agents/` and `skills/` directories from the local `sources/cursor-plugins/harness/pstack/claude-code/` checkout. Preserve their names, contents, and layout.

From the same pinned checkout, also copy the complete `deslop`, `control-ui`, `control-cli`, and `verify-this` directories from `cursor-team-kit/skills/` into the output's existing `skills/`. Do not copy other Team Kit skills or plugin metadata. If a selected directory is missing or conflicts with a pstack skill directory, fail without replacing the previous output.

`deslop`, `control-ui`, and `control-cli` satisfy existing references by name. `verify-this` is available for explicit use, not a required workflow step. Extraction does not rewrite references or claim that Cursor command syntax works in Codex.

From the repository root, run `uv run stages/pstack/extract/extract.py --output <destination>` with that directory. This replaces the entire destination tree. Keep drafts and verification records outside it.
