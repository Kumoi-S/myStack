# Local worker handoff

Independent check passed on 2026-12-13.

- Input `8d4ec8f1da28e46d1b0123723c0b3fb6617692f8`
- Result `b957362be9ec7852e6689cdd786bb54b702d508c`

Only the six files that dispatch or recover local workers changed. All 586 paths and five executable bits match the input. The active skill path passes through the kickoff. Setup and both invocation settings are unchanged. The minimal-change and single-source checks passed.

The launch and recovery commands are unchanged from the [previous run](cli.md#rerun-on-merged-main). The [new replay](cli.md#isolated-worker-replay-on-2026-12-13) checked concurrent sessions, recovery and two missing receipts. The independent verifier ran the same command on both commits. The PR decisions were simulated.
