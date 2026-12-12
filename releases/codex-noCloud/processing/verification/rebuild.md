# Rebuild from merged main

The [Matt package](../../../matt-codex/output/) passed its [delivery check](../../../matt-codex/processing/verification/final.md). pstack has no final package.

## What needs your review

Review [how pstack calls translate to Codex](../codex-naming-map/cursor-codex.md). If you approve this revision, mark it `done`. Give separate permission to apply it. No installation is part of this review.

The [independent reviews](../codex-naming-map/review_comments_20261212_224100/01-裁定.md) cover this revision. The map remains at `ready-for-human`.

## What the rerun checked

Both extractions started in empty directories at [`c103c41`](https://github.com/Kumoi-S/myStack/commit/c103c410b4f68e522c05b61c2691d3c0baa3fe4e). The rerun applied each recorded change to the previous verified tree. Independent verifiers checked each result against its requirements. All paths, file contents and Git modes matched the recorded trees.

- Matt has 30 skills in 85 files. The output matches the verified copy.
- pstack had 64 skills and two agents after [role selection](../role-models/). The [timer](codex-heartbeat/desktop.md#rerun-on-merged-main) and [local workers](local-worker-fallback/cli.md#rerun-on-merged-main) passed fresh tests. The [role checks](role-models/result.md) traced setup and dispatch without writing a user configuration.

## Added after the rebuild

The [worktree audit](worktree-audit/result.md) now checks Codex activity before suggesting cleanup. Its [verified tree](../worktree-audit/) replaces the role selection tree as the input to the naming map. Incomplete history blocks `safe` even for a merged branch.

## Before installation

Keep the packages separate. They both use `$tdd` and `$teach`. Matt teaches concepts and guides test-first development. pstack explains existing work and tests bug fixes. Copying both into one skills directory would overwrite one version of each.
