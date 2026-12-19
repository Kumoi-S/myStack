# Run pstack workers locally

Use a separate Codex CLI session for each worker. Put the launch and recovery instructions in `skills/swarm/SKILL.md`. Refer to them from the other workflows.

## Launch and recovery

- Give the worker its task, starting commit SHA, working directory, expected result and acceptance criteria. Supply any uncommitted inputs explicitly.
- Read-only workers can share a clean checkout pinned to the same SHA. Give each writer, build or service a separate worktree, output directory and ports.
- Select the requested role or race model from `codex debug models`. For a role with no line in the user configuration, use that role's default from `setup-pstack`. Only an explicit `auto` or `inherit-parent` uses the caller's model. Report a blocker if the CLI, required model or access is unavailable.
- Pipe the brief to `codex exec -C <worktree> --sandbox <read-only|workspace-write> --model <model> --json -`.
- The dispatcher keeps one record per worker in `.agents/workers/` in the coordinating checkout. Record the session ID, branch, worktree, starting SHA, last saved commit, result path, completion event and exit status. Give the next owner the record path.
- If a worktree is gone, check out the last saved commit in a new one. Report any missing uncommitted work.
- Require the result named in the brief. A session can emit `turn.completed` and exit 0 even if every command failed.
- In Autopilot, replace a stuck owner immediately on a separate branch and worktree. Wait for the old writer to stop before reusing its branch.

## Calls to change

| File under `skills/` | Replace | Keep |
| --- | --- | --- |
| `swarm/SKILL.md` | Cloud dispatch and `cloud_base_branch` with parallel local sessions at the requested SHA | Slices, race rules, model selection, retries and missing results |
| `poteto-mode/playbooks/autopilot-full.md` | Each cloud owner with a local owner on a separate PR branch | Decision trail, independent proof, CI and merge gates |
| `poteto-mode/playbooks/shipping.md` | Each cloud verifier with an independent local verifier for that PR | Run the user path on parent and head. Missing UI or CLI access blocks the verdict. |
| `poteto-mode/playbooks/session-pickup.md` | Cloud session URL with the project's worker record | Transcript and branch pickup |
| `poteto-help/SKILL.md` | Cloud workers and machines with local sessions and worktrees | When to use a swarm and how to avoid conflicting writes |

For any other cloud dispatch or recovery call, record its purpose and local equivalent. Stop if the purpose is unclear.
