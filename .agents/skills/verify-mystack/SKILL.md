---
name: verify-mystack
description: Use $verify-mystack to check myStack release trees, Codex skill settings, worktree reports and seven coding tasks through a private draft PR. Collect evidence for the independent verifier.
disable-model-invocation: true
---

# Verify myStack

Read the [feature map](features/README.md) and choose the requested paths. For release checks, read the release's `orchestration.md` and the selected stage's `verification.md` at the revision under test. An independent verifier checks each stage. Stop on a failed check or a missing dependency. Before opening or updating a release Draft PR, confirm all stage verdicts and the final check apply to the files being submitted.

## Launch

Use PowerShell at the myStack root. Initialize a fresh checkout once.

```powershell
git submodule update --init --recursive
uv sync --locked
```

Keep one run ID and one trusted commit for the run. The release drives inspect committed objects. The benchmark reads the pinned inputs and the run's local candidate files. An uncommitted release change is outside that snapshot. For another local revision, set `$rev` to its full commit ID.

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

Follow the [seven-task procedure](features/pr.md). Prepare a fresh workspace for each task. Give each worker only its prompt and starting files. Review the solutions before running them. Require all seven tasks and all eight test groups, including both sides of task 10. A standalone smoke check cannot pass this gate.

For a local result, require `PASS suite`. For a GitHub end-to-end result, also require `PASS pr` for the same revision and candidates. Run the live step only in the authorized private sandbox. If it is unavailable or unauthorized, report the local result and mark GitHub verification untested.

## Evidence

The helpers store the commit in `$proof/revision.txt`. Each drive writes `$proof/<action>.txt` once. Check `$LASTEXITCODE` after each command, then read its file. A pass applies only to that drive. A drive that reports `BLOCKED` exits 2. Other errors fail the run. A missing or unfinished file cannot establish a pass. Use a new ID for retries.

For manual drives, create the evidence directory first with `New-Item -ItemType Directory -Force $proof`. Add `notes.md` in the same directory. Record the goal, entry points, commands, observed changes, unresolved checks and limits. Label live observations, simulations, failures, blockers and untested paths separately. Keep account details and raw evidence local. Share a redacted summary with the verifier.

To check the helpers themselves, run `uv run --locked python "$v/test_verify.py" -v`. These tests use temporary Git data and simulated GitHub responses. They do not contact GitHub.

## Cleanup

The helpers release their temporary directories on exit. The PR helper closes the draft and removes its two branches only at their expected commits. Check [PR cleanup](features/pr.md) after a failure or interruption. Remove only resources created by this run. Confirm `Get-ChildItem $proof` still lists the evidence. Leave release files, approvals, installations and unrelated sessions alone.

When a user path changes, update its recipe with `$maintain-verification-skill`.
