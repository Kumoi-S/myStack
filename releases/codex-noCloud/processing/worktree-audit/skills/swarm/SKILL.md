---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for $swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
disable-model-invocation: true
---

# Swarm

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.

## Start

Open a todolist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Resolve `swarm workers` for all workers before fan-out. For a race or comparison, record each named arm's model and effort up front. Follow [local launch and recovery](#launch-and-recovery).
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Start all N [local sessions](#launch-and-recovery) in parallel at the requested commit SHAs.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a launched worker drops out, proceed with N-1 and note it. A rejected model or effort blocks the run. Follow [local launch and recovery](#launch-and-recovery).

## Phase C: Aggregate

If the named result is missing or omits a required SHA or measurement method, discard the attempt. Retry the same brief once in a fresh [local session](#launch-and-recovery) with the same starting SHA, model and effort, including any race override. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.

## Launch and recovery

Apply the [dispatch checks](../poteto-mode/SKILL.md#subagents) before every launch, retry or replacement, including Autopilot owners and shipping verifiers. Read `swarm workers` from the confirmed table in `~/.cursor/rules/pstack-models.mdc` even for races.

- Use the saved `Run` pair. Only an explicit `auto` or `inherit-parent` selects the caller's actual model and reasoning effort. Resolve both before starting the CLI.
- A model named for a race or comparison arm overrides the role's model for that arm alone. Use the arm's requested effort if given, otherwise keep the resolved effort. Never change the named model to fit an effort.
- If the table is missing, unconfirmed or incomplete, the caller's required settings are unknown, or a choice is unavailable or rejected, stop before further launches. Report `BLOCKED` and direct the user to `$setup-pstack`. Never rely on CLI defaults.

1. Check the CLI, access and each resolved `(model, effort)` against `codex debug models` before launching any worker. Report `BLOCKED` if a check fails. On retry or recovery, recheck the recorded pair and keep it unchanged.
2. Read-only workers can share a clean checkout at the same SHA. Give each writer, build or service its own worktree, output directory and ports. Check out the requested commit in each worktree and confirm its SHA with `git rev-parse HEAD`.
3. Give each worker its task, starting SHA, working directory, expected result and acceptance criteria. Supply uncommitted inputs explicitly. Name the result path for a file or describe the report to return.
4. Start a separate local Codex CLI session per worker. Pipe the brief to `codex exec -C <worktree> --sandbox <read-only|workspace-write> --model <model> -c 'model_reasoning_effort="<effort>"' --json -`. Use `read-only` for readers and `workspace-write` for workers that need to write.
5. The dispatcher keeps one record per worker under `.agents/workers/` in the coordinating checkout. Record the resolved model and effort, session ID, branch, worktree, starting SHA, last saved commit, result path, completion event and exit status. Use the starting SHA for the last saved commit until the first commit. Update it after each commit. Save returned reports at their recorded paths. Give the next owner the record path.
6. Require the named result from this attempt and check it against the brief. A session can emit `turn.completed` and exit 0 even if every command failed.

If the worktree is gone, check out the last saved commit in a new worktree and report any missing uncommitted work. In Autopilot, replace a stuck owner immediately on a separate branch and worktree. Wait for the old writer to stop before reusing its branch.
