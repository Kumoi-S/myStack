---
name: verify-mystack
description: Use $verify-mystack to check myStack release trees, Codex skill settings, worktree reports and seven independent Codex threads through a temporary private GitHub repository. Collect evidence for the independent verifier.
disable-model-invocation: true
---

# Verify myStack

Read the [feature map](features/README.md) and choose the requested paths. For stage changes, [review the stage rules](features/trees.md#review-stage-rules) even before a rebuild. For release checks, follow the release's `orchestration.md` and apply the same review to each stage at the revision under test. An independent verifier checks each stage. Stop on a failed check or a missing dependency. Before opening or updating a release Draft PR, confirm all stage verdicts and the final check apply to the files being submitted.

## Launch

Use PowerShell at the myStack root. Initialize a fresh checkout once.

```powershell
git submodule update --init --recursive
uv sync --locked
```

Keep one run ID and one trusted commit for the run. The release drives inspect committed objects. The benchmark starts from the pinned inputs. Use the checked-out verifier at that commit. An uncommitted release change is outside that snapshot. For another local revision, set `$rev` to its full commit ID.

```powershell
$v = '.agents/skills/verify-mystack/scripts'
$id = [guid]::NewGuid().ToString('N')
$proof = ".agents/verify-mystack/$id"
$rev = git rev-parse HEAD
```

## Doctor

Run the doctor for your path. Check the printed revision and source pins. The release doctor must list the expected stages. For end-to-end checks, use the [seven-task procedure](features/pr.md) and its toolchain checks.

```powershell
uv run --locked python "$v/verify.py" doctor --ref $rev
```

## Drive

Choose individual commands. The release checks read Git trees. The audit runs the selected revision's Bash scripts in a temporary directory. See [worktrees](features/worktrees.md) for Git Bash on Windows.

```powershell
uv run --locked python "$v/verify.py" matt --ref $rev --run $id
uv run --locked python "$v/verify.py" pstack --ref $rev --run $id
uv run --locked python "$v/verify.py" audit --ref $rev --run $id
```

## End-to-end verification

Use the [seven-task procedure](features/pr.md) for exact commands and recovery. Start with `suite.py doctor`. Verify the active GitHub account and its permissions before creating anything. Use the confirmed model and effort for verification workers.

1. Run `suite.py threads`. It creates a private repository with GitHub CLI, pushes the pinned starting files and fetches one checkout per task. The helper in `scripts/app_threads.py` starts one new top-level Codex thread per checkout. Keep the seven thread and turn IDs in the local run directory.
2. Review the source changes. Run `suite.py suite --reviewed <digest>` on the trusted files. Check all eight test groups, including both parts of task 10.
3. Run `suite.py pr`. It checks the thread receipts and local results, opens a draft, fetches both commits, repeats the tests and removes the temporary repository.

Require `PASS threads`, `PASS suite` and `PASS pr` for this run. A single smoke test, a local pass or a worker's report cannot establish end-to-end coverage.

## Evidence

The helpers store the commit in `$proof/revision.txt`. Each drive writes `$proof/<action>.txt` once. Check `$LASTEXITCODE` after each command, then read its file. A pass applies only to that drive. A drive that reports `BLOCKED` exits 2. Other errors fail the run. A missing or unfinished file cannot establish a pass. Use a new ID for retries.

For manual drives, create the evidence directory first with `New-Item -ItemType Directory -Force $proof`. Add `notes.md` in the same directory. Record the goal, entry points, commands, observed changes, unresolved checks and limits. Label live observations, simulations, failures, blockers and untested paths separately. Keep account details and raw evidence local. Share a redacted summary with the verifier.

To check the helpers themselves, run `uv run --locked python "$v/test_verify.py" -v`. These tests use temporary Git data and simulated GitHub responses. They do not contact GitHub.

## Cleanup

The PR drive closes the unmerged draft and checks the repository identity before deletion. If a run stops early, follow [recovery](features/pr.md#recover-an-interrupted-run) to remove only this run's temporary repository. Confirm `Get-ChildItem $proof` still lists the evidence. Leave release files, approvals, installations and unrelated sessions alone.

When a user path changes, update its recipe with `$maintain-verification-skill`.
