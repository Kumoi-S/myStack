# Seven coding tasks and a private draft PR

An end-to-end run starts with seven independent solutions and ends with the same solutions tested on the two commits read back from GitHub. The [task list](../../../../sources/SOURCES_CODING_AGENT_BENCHMARK.md) defines the required work and test counts. Keep the [launch variables](../SKILL.md#launch) for the entire run.

## Prepare

Use Node.js, pnpm, GCC and Make on PATH. Install Jest once per run outside the worker copies. Use the same Python interpreter for the verifier and pytest. The commands below use PowerShell from the myStack root. Stop on a nonzero exit code.

```powershell
$runner = New-Item -ItemType Directory -Path "$proof/runner" -Force
pnpm --dir $runner.FullName --ignore-scripts add jest@29.7.0
$jest = Join-Path $runner.FullName 'node_modules/jest/bin/jest.js'
uv run --locked --with pytest==9.2.0 python "$v/suite.py" doctor --ref $rev --jest $jest
uv run --locked --with pytest==9.2.0 python "$v/suite.py" prepare --run $id --ref $rev
```

The verifier reads the pinned Git objects. Give each fresh worker access only to its own `$proof/candidates/<task>/prompt.md` and `repo/`. Keep the original checkout, other solutions, tests and verdicts out of its brief. The verifier runs the tests, including `make test` for task 09. Keep the original filenames. Record which worker produced each solution in local notes.

Review each diff before running code or sending it to the private repository. Use trusted candidates only. Temporary directories separate files but do not sandbox code. Keep credentials and private data out of the solutions.

## Run all seven locally

```powershell
uv run --locked --with pytest==9.2.0 python "$v/suite.py" suite --run $id --ref $rev --jest $jest
Get-Content "$proof/suite.txt" | Select-String '^(RESULT|Candidate SHA256|PASS|FAIL|BLOCKED)'
```

Read the parent and head results for each test group. The original must fail as expected. Task 07 lacks `CsvReader` during collection. Task 09 must compile and fail at runtime. The other six groups must complete with failing assertions. Require all 65 candidate tests, no skipped groups, a candidate digest and `PASS suite`. A missing compiler or a failed test runner cannot establish a baseline.

The optional `smoke.py local` command substitutes a fixed addition fix. It checks the test environment only.

## Verify the private PR

Run this step only with authorization to open and close a real draft. Confirm that the configured target is the intended private test repository and that its default branch contains only `README.md`. Keep its name, links, logs and source files local to the trial.

```powershell
$repo = git config --local --get mystack.prTestRepo
if (!$repo) { throw 'No private sandbox configured' }
uv run --locked --with pytest==9.2.0 python "$v/suite.py" doctor --ref $rev --jest $jest --repo $repo
if ($LASTEXITCODE -ne 0) { throw 'Check the private sandbox' }
uv run --locked --with pytest==9.2.0 python "$v/suite.py" pr --run $id --ref $rev --jest $jest --repo $repo
```

The live drive checks the local pass and candidate digest. It pushes only the task source trees to two temporary branches. It checks the open draft, both commit IDs and the eight changed paths, fetches both commits, compares their bytes and reruns all test groups with the original tests kept locally.

Check `$proof/pr.txt` for the same digest, the closed and unmerged draft, removal of both branches, the unchanged default branch and `PASS pr`. A closed PR remains in GitHub history. This trial does not test production CI, merging or a browser UI.

## Cleanup after interruption

Use the branch names and commit IDs recorded in the local log. Inspect the draft with `gh pr view` and the branches with `git ls-remote` against the configured repository. Close only this run's unmerged draft. Remove only its two temporary branches if they still point to the recorded commits, using an explicit lease for each. Stop and report any unexpected change. Preserve the evidence and use a fresh ID on retry.
