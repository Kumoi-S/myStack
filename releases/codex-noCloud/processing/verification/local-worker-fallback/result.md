# Local worker handoff

Independent check passed on 2026-12-12.

- Input `a9bdc065b2e98b1317837b27e8e36e55c679762f`
- Result `eecf1529cf081793276b62dba91b2af887763003`

All six worker changes match the previously tested files byte for byte. The seven launch and recovery links resolve. The 11 authoring and invocation changes passed through unchanged. All 586 paths and five executable marks match the input.

The [CLI test](cli.md) covers parallel sessions, isolation, missing results, recovery with the original checkout offline and an independent parent and head comparison. All four negative PR cases stayed blocked. This check reused the recorded sessions.
