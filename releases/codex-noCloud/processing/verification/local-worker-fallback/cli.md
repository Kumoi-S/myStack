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

## Retest with the final launch instructions

The first fixture kept its records at the fixture root. The retest used the coordinating checkout's previous worker directory. The dispatcher's command log shows the model argument for each session. The result streams alone do not show it.

```sh
codex exec -C reader --sandbox read-only --json --model gpt-6.3-astra - > exact-reader.jsonl
codex exec -C writer-exact --sandbox workspace-write --json --model gpt-6.3-astra - > exact-owner.jsonl
codex exec -C recover-exact --sandbox read-only --json --model gpt-6.3-astra - > exact-pickup.jsonl
```

- Reader `01a269f7-7676` and owner `01a269f7-7a4f` overlapped for 25 seconds. Both reported the full `test-input` SHA and the same greeting. The owner wrote `receipt.txt` on `exact-owner`. The original and reader checkouts stayed clean.
- The dispatcher saved each report and recorded the starting SHA as the last saved commit. After the owner saved the receipt, the dispatcher updated that field to `40d63a84dee2c16e86c805f3fc49956deb862de6`.
- With the old checkout offline, replacement `01a269f8-2506` read `exact-owner.json` from that directory. It verified both commits, the saved report and the receipt against the live command. All three sessions emitted `turn.completed` and exited 0.

## Rerun on merged main

On 2026-12-12, five Codex CLI 0.177.3 sessions ran the same greeting test in fresh local clones. The test used `gpt-6.3-astra` from `codex debug models`. Each brief went to standard input.

```sh
codex exec -C <checkout> --sandbox <mode> --json --model gpt-6.3-astra --ephemeral -
```

All five sessions returned `turn.completed` and exit code 0. The dispatcher saved each record in the previous worker directory. Only the owner had write access.

| Session prefix | Result |
| --- | --- |
| Reader `01a26a7a-ea34` and owner `01a26a7a-ea2d` | The turns overlapped for 19 seconds. Both reported `d2c958f`. Only the owner wrote `receipt.txt`. The reader and original checkout stayed clean. |
| Inspector `01a26a7b-b5ca` | Checked the receipt before the dispatcher saved it. |
| Verifier `01a26a7b-b5bf` | Ran `./greet.ps1` on `0a66f9e` and `d2c958f`. Both exited 0. The output changed from `hello` to `hello from test input`. |
| Replacement `01a26a7c-9e01` | With the owner checkout offline, verified saved commit `87933bfdfd2f79fa69ebe7afe68b1125fc0b1aec`, its parent and the receipt against a fresh run. |

The local simulation passed with an independent comparison and green CI. Eight cases blocked acceptance. Five lacked a receipt, a report, a successful owner command, a verdict or evidence from the head run. The other three used self-review, a blocked verifier or failing CI. The simulation used copies of the session records. It did not run a live PR, trigger CI or force a shell failure.

### Launch after role selection

A separate read-only session (`01a26a85-8f69`) tested the command from the [role selection step](../../role-models/skills/swarm/SKILL.md#launch-and-recovery). The CLI listed `high` for the test model. With both arguments set, the session returned `d2c958f` and `hello from test input`. Both commands exited 0. This test did not run setup or save a role choice.

```sh
codex exec -C reader --sandbox read-only --model gpt-6.3-astra -c 'model_reasoning_effort="high"' --json --ephemeral -
```

## Replay with the new work directory

On 2026-12-13 the coordinator copied the five recorded reports and their session records to `.agents/workers/` under a disposable coordinator directory. Only the result paths in the copies changed. It read all five reports there, matched the overlapping reader and writer sessions, and confirmed the original writer checkout was unavailable. The replacement commit, its parent and the receipt matched the saved record and a fresh run of the greeting.

Withholding the owner's report blocked acceptance even though the recorded exit was 0. Restoring it allowed the same record to pass. This replay reused the five earlier sessions. It did not launch new model sessions.

## Isolated worker replay on 2026-12-13

Using the launch instructions from `961ed5f`, standalone Codex CLI 0.177.3 listed `gpt-6.3-astra` with `high` in `codex debug models`. Eight fresh sessions used stdin briefs with absolute worker and skill paths. The dispatcher filtered runtime pipes and GitHub tokens as in `app_threads.py`.

`codex exec -C <clone> --ephemeral --sandbox <read-only|workspace-write> --model gpt-6.3-astra -c 'model_reasoning_effort="high"' --disable apps --disable plugins --disable multi_agent --disable multi_agent_v2 --json -`

- **Live dispatch.** Reader and writer turns overlapped for 23.659 s at non-default `329cce9`. Only the writer created a receipt. The coordinator remained clean at `bb4c926`.
- **Live pickup.** The writer receipt matched the prebuilt fixture snapshot `5afd1b4` byte for byte. With the writer clone offline, a fresh reader followed the handoff and verified both Git and checkout SHA-256 hashes. No work was lost. No worker commit was made.
- **Live negative case.** Two fresh sessions at `329cce9` used identical briefs, model and effort. Both returned `turn.completed` and exit 0 without the required receipt. Acceptance stayed blocked after one retry.
- **Simulated PR decisions.** Hold on owner evidence, green CI or both. Two independent runs withheld verdicts when Windows PowerShell denied script execution and when Git could not verify parent ownership. With command-local `git -c safe.directory=<clone> -C <clone> rev-parse HEAD`, an independent pwsh verifier ran `./greet.ps1 Ada` on both revisions. Parent `bb4c926` printed `Hello!` and head `329cce9` printed `Hello, Ada!`, both exit 0. Only this evidence passed the verification gate. This simulation did not contact GitHub.
