# Scheduled turns and local workers

A user can leave a timed wait in the original thread or resume a local job from its last saved commit.

## Sub-features

- `wake` checks the thread, a fresh state change and timer removal.
- `recovery` checks concurrent sessions, isolation and a lost checkout.
- `verdict` requires independent evidence on both commits.

## How to get to it (user POV)

In Codex Desktop, start a timed wait in the test thread. For a local handoff, use `$swarm` and the session pickup and shipping playbooks in `$poteto-mode`.

## Driving it with Desktop and Codex CLI

Preconditions: Use a dedicated test thread and an authorized candidate. For worker tests, use a confirmed model and disposable checkouts. Create `$proof` for this run before scheduling. Read the `codex-heartbeat` and `local-worker-fallback` verification files under `stages/pstack/`.

- **Wake.** Schedule a heartbeat in the test thread to read `state.txt` from the run directory and delete itself when the file contains a value. Only after scheduling, run `[guid]::NewGuid().ToString('N') | Set-Content "$proof/state.txt"`. Compare the echoed value with `Get-Content "$proof/state.txt"`. Check the same thread resumed and the automation list no longer contains this timer.
- **Dispatch.** Check `codex debug models` against the confirmed selection. Give a reader and writer separate checkouts at the same non-default commit. Ask both to report `git rev-parse HEAD` and only the writer to save a receipt. Start them concurrently via `$swarm`. Check the original checkout stays clean. Inspect `.agents/workers/` for overlapping sessions, model, effort, starting SHA, branch, path, result, saved commit, completion and exit.
- **Recover.** Make only the disposable writer checkout unavailable. Ask a fresh worker to retrieve the receipt from the saved commit. Repeat with the expected receipt missing. Retry once with the same brief, commit, model and effort in a fresh session. A second missing receipt blocks acceptance even if both workers exit with code 0.
- **Verify.** Have an independent verifier run the same user action on parent and head. Record both observations. Withhold the verdict if only the owner or CI provides evidence.

## Gotchas

Delete a leftover test timer by its ID on failure. Keep session data private. A scheduled turn cannot establish event wake. The [benchmark threads](pr.md) prove only the app-server path. Check CLI recovery and Desktop wake separately.
