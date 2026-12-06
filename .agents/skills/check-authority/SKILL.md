---
name: check-authority
description: "Use only when explicitly called."
---

Check Git file modes between the stage input and its submitted output. Do not modify files, their modes, or the index.

1. Use the input and candidate tree IDs supplied in the handoff. For an uncommitted candidate, the worker prepares the scoped index and supplies its tree with `git write-tree`. Confirm the submitted tree covers the intended output; do not substitute `HEAD` or filesystem permissions. If the snapshot omits intended unstaged or untracked output, report blocked.
2. From the repository root, run `uv run python tools/check_file_modes.py BEFORE AFTER`. Use `REV:path` for subtrees, and `--before-repo` for source in a submodule. Compare distinct subtrees separately if an extraction assembles several source directories. Use `--exact` for unchanged copies: compare all paths, object IDs and modes.
3. For adaptations, the default compares the sets of executable paths. Pass only declared exceptions: `--move OLD NEW` (append `/` to both for a directory), `--add-executable PATH`, or `--drop-executable PATH`. Never infer a rename from similarity or add exceptions to clear a failure.
4. Report the checked tree IDs and pass, fail or blocked. For failed checks give the reported paths and modes. Acceptance only applies to this candidate; do not carry it to changed output or inputs without rechecking.
