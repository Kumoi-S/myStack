# Extract pstack agents and skills

Copy `agents/` and `skills/` from `sources/cursor-plugins/harness/pstack/claude-code/`. Add `deslop`, `control-ui`, `control-cli`, and `verify-this` from `sources/cursor-plugins/cursor-team-kit/skills/` to the extracted `skills/` directory.

From the repository root, run `uv run stages/pstack/extract/extract.py --output <destination>`. A missing input or a name collision leaves the previous output unchanged.
