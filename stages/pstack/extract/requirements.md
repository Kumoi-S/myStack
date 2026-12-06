# Extract pstack agents and skills

Replace the intermediate output directory specified by the release with the complete `agents/` and `skills/` directories from the local `sources/cursor-plugins/harness/pstack/claude-code/` checkout. Preserve their names, contents, and layout.

From the repository root, run `uv run stages/pstack/extract/extract.py --output <destination>` with that directory. This replaces the entire destination tree. Keep drafts and verification records outside it.
