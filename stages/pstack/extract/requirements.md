# Extract pstack agents and skills

Copy `agents/` and `skills/` from `sources/cursor-plugins/harness/pstack/claude-code/`. Add `deslop`, `control-ui`, `control-cli`, and `verify-this` from `sources/cursor-plugins/cursor-team-kit/skills/` to the extracted `skills/` directory.

Select the personal setup skill during extraction. Copy `sources/mine/setup-pstack-models/` to the extracted `skills/setup-pstack/` path, replacing the upstream setup directory. This is source selection, not a later overlay. In the selected copy, adapt only the frontmatter name to `setup-pstack` and keep the explicit-invocation policy. Do not pass the selected personal skill through unrelated stages.

From the repository root, run `uv run stages/pstack/extract/extract.py --output <destination>`. A missing input or a name collision leaves the previous output unchanged.
