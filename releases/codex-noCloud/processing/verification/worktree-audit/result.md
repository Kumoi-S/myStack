# Worktree activity before cleanup

Independent verification passed on 2026-12-13.

- Input `8d53a688f65603c104edb48aa28d7f062ef6562c`
- Result `edb16d514b02533329ee305a092fe108be77cc92`

Only the [cleanup playbook](../../worktree-audit/skills/poteto-mode/playbooks/worktree-cleanup.md) and [audit script](../../worktree-audit/skills/poteto-mode/scripts/worktree-audit.sh) changed. All five executable paths kept their Git modes.

## Recheck after the role changes

The script matches the previous build. The playbook now uses the resolved worker role. Bash syntax and all fixture tests passed again. In the simulated Desktop trace, the later archived update for `app` won at Unix time `1736035200`. No activity crossed into `app-2`. The reviewer checked both pagination levels against the Desktop tool definitions without reading private chats. The minimal-change and single-source checks passed.

## Prior evidence

The [fixture tests](../../../../../stages/pstack/worktree-audit/test.sh) ran the script in Git Bash 5.3 with jq 1.8.1. They supplied Git and PR responses, a fixed clock and synthetic activity.

| Evidence | Result |
| --- | --- |
| Merged branch, complete history, last match one second before the five-day threshold | `verify-recent-chat` |
| Same case at exactly five days | `safe` |
| No match, complete history | `safe` for a merged branch and `review` for an unmerged branch without a PR |
| Incomplete history | `verify-recent-chat` for a recent match and `review` otherwise |
| Duplicate rows, extra fields or invalid times | No affected row reached `safe` |
| Tracked changes | `hold-wip` took priority |
| An open or draft PR appeared after a closed or merged PR for the same branch | `hold-open-pr` took priority |

The first review caught three errors. A JSON parser could hide duplicate keys or round a fractional time. One malformed record could erase a known match. A closed PR could hide an open one. The revised script checks raw tab-separated fields, retains the newest valid time and looks for open or draft PRs across all returned records for the branch.

The writing review found fixed coverage labels in the example. The revised command passes each worktree's own values. With identical five-day-old timestamps on two merged branches, the example produced `review` for the incomplete history and `safe` for the complete one.

The report kept paths with spaces separate, skipped a path with a tab and listed the largest worktree first. A run against this checkout with `-b main` produced only the header. Git listed no linked worktrees.

## What Desktop can establish

A live check of the current thread followed a turn cursor to another turn and two item cursors to distinct items in the same turn. The history listing exposed a separate cursor for archived threads.

In a separate simulation, a CLI thread in the main checkout touched `app`. An archived subagent worked inside `app`. The newer update won. Neither match counted for `app-2`.

The playbook uses the newest matching thread update time as `last_ts`. That time can be later than the last file operation. The agent must mark coverage incomplete when it cannot verify all sources, including CLI and subagent sessions. The tests did not establish full visibility into a user's history. No worktree was removed.
