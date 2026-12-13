---
name: verify-mystack
description: Checks myStack release trees, skill settings and worktree reports. Use $verify-mystack for release checks or to test pstack delegation on seven coding tasks through a temporary private GitHub repository.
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

Keep one run ID and one trusted commit for the run. The release drives inspect committed objects. The benchmark starts from the pinned inputs. Use the checked-out verifier at that commit. For the seven tasks, you can select a separate pstack release commit. An uncommitted release change is outside that snapshot. For another local revision, set `$rev` to its full commit ID.

```powershell
$v = '.agents/skills/verify-mystack/scripts'
$id = [guid]::NewGuid().ToString('N')
$proof = ".agents/verify-mystack/$id"
$rev = git rev-parse HEAD
```

## Doctor

Run the doctor for your path. Check the printed revision and source pins. The release doctor must list the expected stages. The [seven-task procedure](features/pr.md) has its own preflight.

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

Follow the [seven-task procedure](features/pr.md). Only the coordinator uses GitHub. The `threads` command checks access and proves that Codex can write and independently review a file through **subagents v1** before it creates a repository.

Test the skill as written. Give it the original task, the requested outcome and the workspace limits. Leave the method to the skill. Have an independent reader [compare the recorded work with the release playbook](features/pr.md#check-how-pstack-solved-each-task) before running candidate code.

Stop and invalidate the run if v1 is unavailable or a task lacks delegated work or independent inspection. Never switch to v2. Tell the user immediately when you need help. Give the failed action, what it prevented and the specific help needed.

Require all four drives and the independent review to pass. Explain what the implementer changed, what another agent checked on that version, what failed and how it recovered. Separate first attempts, repairs and reused answers. State what the evidence cannot establish.

## Evidence

The helpers store the commit in `$proof/revision.txt`. Each drive writes `$proof/<action>.txt` once. Check `$LASTEXITCODE` after each command, then read its file. A pass applies only to that drive. A drive that reports `BLOCKED` exits 2. Other errors fail the run. A missing or unfinished file cannot establish a pass. Use a new ID for retries. Follow [recovery](features/pr.md#recover-an-interrupted-run) to reuse eligible results.

For [skill discovery and setup](features/skills.md) or [scheduled turns and worker recovery](features/runtime.md), create the evidence directory first with `New-Item -ItemType Directory -Force $proof`. Add `notes.md` in the same directory. Record the goal, entry points, commands, observed changes, unresolved checks and limits. Label live observations, simulations, failures, blockers and untested paths separately. Keep account details and raw evidence local. Share a redacted summary with the verifier.

To check the helpers themselves, run `uv run --locked python "$v/test_verify.py" -v`. These tests use temporary Git data and simulated GitHub responses. They do not contact GitHub.

## Cleanup

The PR drive closes the unmerged draft and checks the repository identity before deletion. If a run stops early, follow [recovery](features/pr.md#recover-an-interrupted-run) to remove only this run's temporary repository. Confirm `Get-ChildItem $proof` still lists the evidence. Leave release files, approvals, installations and unrelated sessions alone.

When a user path changes, update its recipe with `$maintain-verification-skill`.
