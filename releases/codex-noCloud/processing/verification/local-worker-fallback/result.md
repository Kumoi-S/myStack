# Local worker handoff

Independent check passed on 2026-12-13.

- Input `4b54958fd48fe161d9da25505f9fa4801c1a87a4`
- Result `122a0623454c9fa85f1ffdfb87c4df3d2ef5e6ef`

The worker instructions now save records under `.agents/workers/`. The [path replay](cli.md#replay-with-the-new-work-directory) recovered the saved result from the new directory and rejected the missing report. The launch and recovery logic is unchanged. The seven launch and recovery links resolve. The 11 authoring and invocation changes passed through unchanged. All 586 paths and five executable marks match the input.

The [rerun](cli.md#rerun-on-merged-main) used five fresh CLI sessions. An independent verifier matched their reports to the session records and checked the recovered commit. All eight negative cases blocked acceptance in the simulation.
