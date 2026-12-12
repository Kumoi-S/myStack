# Verify seven coding tasks through GitHub

One run uses one new private repository and one fresh Codex app-server thread per [task](../../../../sources/SOURCES_CODING_AGENT_BENCHMARK.md#必测任务). Only the coordinator uses GitHub. Keep the repository name, thread IDs and logs local. Use the [launch variables](../SKILL.md#launch) throughout. Stop on any nonzero exit and follow [recovery](#recover-an-interrupted-run).

## Check access before creating anything

Use an account authorized to create and delete a disposable private repository and open and close a draft PR there. Check the active login on github.com. This helper requires visible `repo` and `delete_repo` scopes. If it cannot verify both, it stops. Never substitute an existing repository.

```powershell
gh --version
gh auth status --active --hostname github.com
gh api user --jq .login
```

Put standalone Codex CLI, Node.js, pnpm, GCC and Make on PATH. On Windows, check `Get-Command codex`. A Desktop executable can list models even when it cannot run commands in an independent session. Use the project's locked Python environment.

Choose the model ID and reasoning effort explicitly. For pstack, use the confirmed `swarm workers` Run pair from `$setup-pstack`. Check both values in `codex debug models`. The doctor also checks the app-server catalog.

```powershell
$model = Read-Host 'Confirmed model ID'
$effort = Read-Host 'Confirmed reasoning effort'
$runner = New-Item -ItemType Directory -Path "$proof/runner" -Force
pnpm --dir $runner.FullName --ignore-scripts add jest@29.7.0
$jest = Join-Path $runner.FullName 'node_modules/jest/bin/jest.js'
$pair = @('--model', $model, '--effort', $effort)
uv run --locked --with pytest==9.2.0 python "$v/suite.py" doctor --ref $rev --jest $jest @pair
```

## Start the conversations

```powershell
uv run --locked --with pytest==9.2.0 python "$v/suite.py" threads --run $id --ref $rev --jest $jest @pair
Get-Content "$proof/threads.json"
```

The helper repeats the access checks and creates a private repository with `gh api user/repos`. It pushes only the pinned starter files to `main`. Each sparse checkout fetches that commit, exposes one task in the working directory and drops its remote. The verifier keeps the tests outside these checkouts.

One stdio app-server session calls `thread/start` and `turn/start` once per task. Each thread starts with an empty history, its own working directory and its own prompt. The helper disables delegation. A fork, resumed conversation, subagent result or completion for another turn cannot fill a slot. The threads are ephemeral. Check seven distinct thread IDs, seven distinct turn IDs and seven completed turns in the receipt.

## Review and test

Read the files under `$proof/candidates/<task>/repo/` against the pinned originals. Check all eight edited source files. Run only trusted code. The test directories provide no system-level isolation. If a solution needs edits, stop this run and use a fresh ID. Keep a local note of your review.

```powershell
$digest = (Get-Content "$proof/threads.json" -Raw | ConvertFrom-Json).digest
uv run --locked --with pytest==9.2.0 python "$v/suite.py" suite --run $id --ref $rev --jest $jest --reviewed $digest
Select-String -Path "$proof/suite.txt" -Pattern '^(RESULT|Candidate SHA256|PASS|FAIL|BLOCKED)'
```

Require all 65 candidate tests and eight failing controls. The original task 07 lacks `CsvReader` during collection. Task 09 must compile and fail at runtime. The other six groups must complete with failing assertions. Check both the Python API and the JavaScript service for task 10. The service uses a mock API.

## Verify the PR and cleanup

```powershell
uv run --locked --with pytest==9.2.0 python "$v/suite.py" pr --run $id --ref $rev --jest $jest
Select-String -Path "$proof/pr.txt" -Pattern '^(RESULT|Observed|Temporary repository|Candidate SHA256|PASS|FAIL|BLOCKED)'
```

The helper matches the revision, pin, repository ID, start commit, completed threads, local test results and candidate digest. It pushes the reviewed solutions to `codex/solutions` and opens one draft against `main`. It checks the eight changed paths and both commit IDs, fetches the base and PR head into a new checkout, compares their bytes and repeats the tests locally.

Require the same digest and 65 passes on readback. Check the draft closed without merging, the repository disappeared and the log ends in `PASS pr`. This does not exercise GitHub Actions, merging, a browser or real HTTP integration.

## Recover an interrupted run

If you stop after creating the repository, inspect `$proof/repo.json` and the last action log. The helper attempts cleanup on a failed dispatch and after a PR trial. If deletion was confirmed, keep the evidence and stop. Otherwise check the repository ID, owner, private visibility, marker, refs and draft. Close only the unmerged draft from this run if it is still open.

```powershell
uv run --locked python "$v/suite.py" cleanup --run $id --ref $rev
```

If the manifest is missing or any identity or remote work differs, leave the repository intact and report the blocker. Never delete by a name prefix alone. Keep the evidence after cleanup. Retry with a new ID.
