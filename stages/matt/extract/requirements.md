# Extract Matt Pocock skills

From the local `sources/mattpocock-skills/` checkout, select every skill listed in `.claude-plugin/plugin.json` and three from `skills/in-progress/`: `writing-beats`, `writing-fragments`, and `writing-shape`. If a writing skill has been published, use its manifest path once.

Replace the intermediate output directory specified by the release with the complete selected directories, each under its skill name.

From the repository root, run `uv run stages/matt/extract/extract.py --output <destination>` with that directory. This replaces the entire destination tree. Keep drafts and verification records outside it.
