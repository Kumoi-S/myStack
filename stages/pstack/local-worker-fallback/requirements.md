# Run pstack workers locally

Trace all cloud worker launches, handoffs and recovery instructions in the release's working copy. Use a separate Codex CLI session for each worker. Put the launch and recovery instructions in `skills/swarm/SKILL.md`. Refer to them from the other workflows.

## Launch and recovery

- Give the worker its task, starting commit SHA, working directory, expected result and acceptance criteria. Supply any uncommitted inputs explicitly.
- Read-only workers can share a clean checkout pinned to the same SHA. Give each writer, build or service a separate worktree, output directory and ports.
- Select the requested role or race model from `codex debug models`. For an unconfigured or inherited role, use the caller's model. Report a blocker if the CLI, required model or access is unavailable.
- Pipe the brief to `codex exec -C <worktree> --sandbox <read-only|workspace-write> --model <model> --json -`.
- The dispatcher keeps one record per worker in `.agents/workers/` in the coordinating checkout. Record the session ID, branch, worktree, starting SHA, last saved commit, result path, completion event and exit status. Give the next owner the record path.
- If a worktree is gone, check out the last saved commit in a new one. Report any missing uncommitted work.
- Require the result named in the brief. A session can emit `turn.completed` and exit 0 even if every command failed.
- In Autopilot, replace a stuck owner immediately on a separate branch and worktree. Wait for the old writer to stop before reusing its branch.

## Preserve each caller's purpose

- Replace cloud base-branch selection with the requested starting SHA. Preserve slice boundaries, race rules, retries and handling of missing results.
- Give each autonomous owner a separate PR branch. Preserve the decision trail, independent proof, CI and merge gates.
- Use an independent local verifier for each PR. Run the user path on parent and head. Missing UI or CLI access blocks the verdict.
- Use the project's worker record for session pickup. Keep transcript and branch recovery available. When a workflow requires evidence from a worker's transcript, restrict access to the relevant project and sessions. Report missing evidence.
- Align help with local sessions and worktrees. Keep guidance on when to use a swarm and how to avoid conflicting writes.

Record each distinct dispatch or recovery purpose and its local equivalent. Stop if the purpose is unclear.
