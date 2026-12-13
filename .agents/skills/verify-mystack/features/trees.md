# Stage inputs and final files

A maintainer can trace a release from the pinned source through its recorded results to the exact files in `output/`.

## Sub-features

- `source` compares selected files and modes with the upstream Git objects.
- `chain` checks the adjacent tree IDs, skill sets, executable paths and recorded pass statements.
- `output` compares the final Git tree ID, including every file mode.

## How to get to it (user POV)

Open `releases/matt-codex/orchestration.md` or `releases/codex-noCloud/orchestration.md`. Follow the build table and the records in `processing/verification/`.

## Review stage rules

Start with the stage's `requirements.md` and `verification.md`. Check both principles independently.

- **Minimal changes.** Compare the requested adaptation with the author's original design and the stage input. For each change, ask what would break if the upstream text or behavior stayed intact. Flag unnecessary rewrites, lost behavior and unrelated edits. When a result exists, check the actual diff against the same requirements.
- **One source of truth.** Can a reader understand the inputs, outputs and steps from `requirements.md`, and the checks, pass criteria and required evidence from `verification.md`? Flag duplicated rules and decisions hidden in scripts or templates. If one rule changed, could another copy still give conflicting instructions?

Keep a separate reference only for material a specific step or check needs on demand. Check that the link says when to open it and what it supplies. Follow it only when that condition applies. Flag any required reading that belongs in the two stage documents.

Record a verdict for each principle. For each finding, cite the file and section and explain the smallest correction. Withhold acceptance on unresolved findings. A review of the rules alone cannot establish that a release passed.

## Driving it with Git and uv

Preconditions: The release doctor lists the build steps. The work is committed and both upstream checkouts match their pins.

- **Matt.** Run `uv run --locked python "$v/verify.py" matt --run $id --ref $rev`. Check the selection against the plugin manifest and three writing skills. Require the last result and output IDs to match.
- **pstack.** Run `uv run --locked python "$v/verify.py" pstack --run $id --ref $rev`. Check the pstack and Team Kit selection. Check that the same map and input went through both internal reviews. The naming verdict and the final check must identify the tree in `output/`. The final check must also identify the naming verdict. Only then share the final files in the Draft PR.
- **Review.** Read `Get-Content "$proof/*.txt"` and compare the results to the stage criteria. For an unchanged copy, assign the two Git tree IDs to `$inputTree` and `$candidateTree`. Run `uv run --locked python tools/check_file_modes.py $inputTree $candidateTree --exact`.

## Gotchas

A recorded pass can be stale. Review its evidence against the current requirements. The helper understands the current build table and verdict format. Investigate a format change before accepting a new layout. A change in the working directory never changes the commit under test.
