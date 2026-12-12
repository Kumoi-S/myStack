# Worktree cleanup advice

A maintainer sees which linked checkouts need review before considering removal.

## Sub-features

- `scope` checks the changed paths and script permissions.
- `fixtures` checks the audit buckets for known histories, Git states and PRs.
- `history` checks how Desktop supplies activity to the script.

## How to get to it (user POV)

Open the worktree cleanup playbook under `skills/poteto-mode/playbooks/` in the pstack audit result. Its shell script reports one row per supported linked worktree.

## Driving it with Bash and Desktop

Preconditions: Select a trusted revision whose doctor lists `worktree-audit`. Put jq and Bash on PATH. On Windows with Scoop's Git, set `$env:VERIFY_BASH = "$HOME/scoop/apps/git/current/bin/bash.exe"`.

- **Fixtures.** Run `uv run --locked python "$v/verify.py" audit --run $id --ref $rev`. Check `Get-Content "$proof/audit.txt"` for syntax and fixture exit codes. Inspect the skipped tab path warning. Confirm the suite exercises tracked edits, open drafts, duplicate activity and the five-day boundary.
- **History.** In an authorized test project, follow the playbook for active and archived threads. Trace a parent thread referencing a sibling and an archived thread in that sibling. Check host, repository, path boundaries and both pagination levels. Send only the exact path, latest timestamp and coverage. Unknown coverage must withhold `safe`.

## Gotchas

The fixture replaces Git, the clock, PR responses and chat activity. It cannot establish live history coverage. Never copy thread content into evidence. Check pinned threads separately. Do not prune or remove worktrees during verification.
