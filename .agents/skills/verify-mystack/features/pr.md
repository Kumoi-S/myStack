# Verify pstack through a private GitHub PR

Use the [launch variables](../SKILL.md#launch) from the myStack root. The [seven tasks](../../../../sources/SOURCES_CODING_AGENT_BENCHMARK.md#必测任务) use pinned starter files and tests. Keep raw evidence and repository details local.

## Prepare the coordinator

Check the active GitHub account. It must be allowed to create and delete a temporary private repository and open and close a draft there.

```powershell
gh auth status --active --hostname github.com
gh api user --jq .login
Get-Command codex, node, pnpm, gcc, make
```

Put the standalone Codex CLI first on PATH. On Windows, launch from a host shell that can run MXC. Stop if MXC fails. Do not retry with elevated sandboxes.

Use the confirmed `swarm workers` model and effort from the global `$setup-pstack` table. The release must read the role table from `AGENTS.md`. If its output lives on another commit, set `$release` to that commit before building `$pair`.

```powershell
$release = $rev
$model = Read-Host 'Confirmed model ID'
$effort = Read-Host 'Confirmed reasoning effort'
$runner = New-Item -ItemType Directory -Path "$proof/runner" -Force
pnpm --dir $runner.FullName --ignore-scripts add jest@29.7.0
$jest = Join-Path $runner.FullName 'node_modules/jest/bin/jest.js'
$common = @('--ref', $rev, '--jest', $jest)
$pair = @('--release-ref', $release, '--model', $model, '--effort', $effort)
```

## Start the conversations

```powershell
uv run --locked --with pytest==9.2.0 python "$v/suite.py" threads --run $id @common @pair
```

Stop on a nonzero exit. Read the last action log and follow [recovery](#recover-an-interrupted-run). Tell the user immediately if you need help with permissions, authentication or model access.

The command checks `gh` for `repo` and `delete_repo` scopes. It installs the selected output in a temporary Codex home, links the existing login when available and copies the global role block. One app-server process runs the preflight and all tasks. It enables subagents v1 and disables v2. A real delegated copy and independent check must succeed before `gh` creates a repository. To diagnose setup alone, replace `threads --run $id` with `doctor`. This repeats the live preflight.

The coordinator pushes only the starters. Each new task gets its own checkout without a remote and a fresh top-level thread. The first request includes the pinned task, `$poteto-mode`, the delivery goal and workspace limits. Keep previous findings and evaluator tests out of this request.

## Review and test

1. Inspect `$proof/threads.json` and the eight edited files in `$proof/candidates/<task>/repo/`. Compare them with the pinned starters. Check the observed delegates, model choices, tool use and independent reports. Stop on an unexplained role change or an unresolved defect.
2. Record the first review verdict. After a rejection, require a new delegate to make the repair and a fresh reviewer to accept it. Score only the files tested. Claim a first-attempt test pass only if that original answer stayed unchanged. Label reused results with their source run.
3. Run only trusted code. The local test runner uses temporary directories without OS isolation.

```powershell
$digest = (Get-Content "$proof/threads.json" -Raw | ConvertFrom-Json).digest
uv run --locked --with pytest==9.2.0 python "$v/suite.py" suite --run $id @common --reviewed $digest
```

Require all 65 tests to pass and all eight original controls to fail as expected. Task 07 lacks `CsvReader` during collection. Task 09 must compile and fail at runtime. Task 10 covers the Python API and JavaScript service with a mock API. Keep the official score separate from the following regression checks.

## Verify the PR and cleanup

```powershell
uv run --locked --with pytest==9.2.0 python "$v/suite.py" pr --run $id @common
```

Check `pr.txt` for both commit IDs, the same candidate digest and the same results after the coordinator fetches both commits. Confirm the draft closed unmerged and the repository was deleted. Require `PASS pr`. This checks neither merging nor GitHub Actions.

## Check known regressions

After PR cleanup, run the fixed Python and Node checks against the same local digest. Only the coordinator sees these cases.

```powershell
uv run --locked --with pytest==9.2.0 python "$v/suite.py" regressions --run $id @common
```

Require `PASS regressions` for overall acceptance. If a case fails, preserve the official score and report the defect. Keep the cases out of fresh blind threads.

- On 04, request page 2 from an empty store and a search with no matches. Both navigation flags must be false.
- On 05, a 40 ms blocking task with a 5 ms timeout must time out. A 20 ms task with a timeout of 2³¹ ms must finish normally.
- With one slot, a timed-out task still executing must keep its slot. With two slots, a fast result must resolve once even when another task blocks the event loop for 50 ms. Check both an immediate result and a result after one resolved promise.

## Recover an interrupted run

If delegation fails, retain the evidence and invalidate the whole attempt. Never reuse a run marked `invalid`. For timeouts or rejected answers, keep completed checkpoints. Each task has 30 minutes, a five-minute idle limit and at most two repair rounds.

Inspect `repo.json` and the last action log. Failed dispatch and PR trials attempt cleanup. If deletion was confirmed, leave the evidence in place. Otherwise verify the repository ID, owner, private visibility, marker, refs and draft. Close only this run's unmerged draft, then run the command below. Stop if the manifest is missing or remote work differs.

```powershell
uv run --locked python "$v/suite.py" cleanup --run $id --ref $rev
```

Retry with a new ID. Keep the same release, verifier, roles, CLI, prompts and starter files. The helper checks the saved receipts and candidate bytes. It creates another private repository and records which answers came from earlier runs. Omit `--resume-from` for a fresh run. Add `--redo <task>` for each accepted answer that needs a new attempt.

```powershell
$prior = $id
$id = [guid]::NewGuid().ToString('N')
$proof = ".agents/verify-mystack/$id"
uv run --locked --with pytest==9.2.0 python "$v/suite.py" threads --run $id @common @pair --resume-from $prior
```

Review all eight files again. Repeat the local suite, PR readback and fixed regression checks.
