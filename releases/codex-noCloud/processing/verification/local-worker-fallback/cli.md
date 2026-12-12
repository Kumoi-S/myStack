# Local worker test

The test used a PowerShell greeting script in a temporary Git repository on 2026-12-12. The parent commit was `0a66f9e6ef24c0400c04c6d3fdeb23b018aa8f80`. The non-default branch `test-input` pointed to `d2c958fd0c6a6800164d64583305b2c1f7fbbcf3`.

Each brief went to standard input. The runner kept each JSON stream and exit code separately.

```sh
codex exec -C <checkout> --sandbox <mode> --json -
```

| Session prefix | Checkout and branch | Mode | Observed result |
| --- | --- | --- | --- |
| `01a269e4-1584` | `reader` on `test-input` | read-only | Reported the full head SHA and `hello from test input`. |
| `01a269e4-12fa` | `writer` on `test-owner` | workspace-write | Wrote the same SHA and greeting to `writer/receipt.txt`. Only this checkout changed. |
| `01a269e4-e4bd` | `writer` on `test-owner` | read-only | Read the owner's record, recovered the branch and SHA, and matched the receipt to a fresh run. |
| `01a269e4-e1d4` | `parent` on `main` and `reader` on `test-input` | read-only | Ran `./greet.ps1` on both commits. Both exited 0. The output changed from `hello` to `hello from test input`. The independent verdict was PASS. |

The reader and writer overlapped from 10:54:45 to 10:55:01 UTC. These four sessions used the configured default model. Each emitted `turn.completed` and exited 0. The original checkout remained clean.

## Recovery after losing a checkout

The owner receipt was saved in commit `932cfd5b4943e7bec79e566db113d4ec222081f6`. With the original `writer` path offline, a replacement used a clean checkout of that commit. This session used `--model gpt-6.3-astra`, a model listed by `codex debug models`.

Session `01a269ea-012a` confirmed that the old path was unavailable. The saved commit matched HEAD, its parent matched the recorded starting SHA and the receipt matched a new run. The session emitted `turn.completed` and exited 0.

## Failure case

Two earlier pairs of sessions inherited the desktop app's runtime settings. Their shells could not start. All four returned 0 and `turn.completed` with no successful commands. The missing SHA and receipt blocked acceptance. A standalone CLI session (0.177.3) outside the app's runtime context succeeded with the same sandbox modes.

The simulated PR rejected four cases using the recorded sessions. A missing verdict, self-review, a blocked verifier and failing CI each kept the merge on hold. Only the independent verdict with green CI passed. The test used no live PR or UI.
