# Benchmark and private draft PR

A maintainer can check the two addition tests on a known bug and fix, then confirm that GitHub shows the same change.

## Sub-features

- `local` runs the two pinned tests in fresh directories.
- `pr` opens a private draft, reads both commits back and reruns the tests.
- `cleanup` checks the closed PR, removed branches and unchanged default branch.

## How to get to it (user POV)

Start with [Coding Agent Benchmark](../../../../sources/SOURCES_CODING_AGENT_BENCHMARK.md) task `00-smoke-test`. To check GitHub, select the separate private sandbox in local Git configuration. The default branch must contain only `README.md`.

## Driving it with uv and gh

Preconditions: Run the smoke doctor. For GitHub, sign in to `gh` as the owner. Confirm the sandbox name and permission to run a live test.

- **Local.** Run `uv run --locked python "$v/smoke.py" local --run $id --ref $rev`. Both assertions must fail on the original multiplication and pass after the helper substitutes addition. An import or execution error fails the drive.
- **Target.** Set `$repo = git config --local --get mystack.prTestRepo`. Run `uv run --locked python "$v/smoke.py" doctor --repo $repo --ref $rev`. Compare the owner, private repository, default branch and SHA with the intended target.
- **Live.** Run `uv run --locked python "$v/smoke.py" pr --repo $repo --run $id --ref $rev`. Check `Get-Content "$proof/pr.txt"`. Expect an open draft with a one-file diff, both commit IDs, the results on both commits and a closed, unmerged PR. The test files stay local.
- **Cleanup.** Run `gh pr list --repo $repo --state all --json url,state,mergedAt` and `gh api "repos/$repo/branches" --paginate --jq '.[] | [.name,.commit.sha]'`. Compare the URL and both temporary names with the log. If interrupted, close only the run's draft. Delete only its two refs after verifying their exact logged commits. Report any drift or uncertain ownership.

## Gotchas

The helper uses a fixed control fix. It does not evaluate a coding agent, exercise `$open-a-pr` or test approval, CI or merge. For a separate agent trial, give the worker only `prompt.md` and a copy of `repo/`. Keep `tests/` with the verifier. A private draft leaves a closed record on GitHub. Never put the test repository name or URL in a public report.
