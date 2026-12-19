# Schedule the next turn in Codex

Change only scheduled waits and the help text that describes them. Paths start at `skills/`.

## Adapt scheduled waits and their help text

Apply the rules by meaning wherever the usage occurs. The examples illustrate each rule. The wording and location can vary. Leave ordinary loops and waits within a turn unchanged.

### Schedule the next turn

In playbooks such as those in `poteto-mode`, replace Cursor's `/loop` with a Codex `heartbeat`. Keep the start condition, interval and stop condition. If the playbook gives no interval, leave it unspecified.

| Before | After |
| --- | --- |
| On the operator's go, arm `/loop 1h` to audit until no delegated work is left, because long runs drift and agents stall silently. | On the operator's go, schedule an hourly `heartbeat` to audit until no delegated work is left, because long runs drift and agents stall silently. |
| When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. Drive a long or stubborn hunt with Cursor's `/loop` command. Confirm the surviving *mechanism* with runtime evidence before step 3's `architect` or an `interrogate` fan-out. | When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. Drive a long or stubborn hunt with a `heartbeat`. Confirm the surviving *mechanism* with runtime evidence before step 3's `architect` or an `interrogate` fan-out. |

### Repeat a check

Keep the scope of each check and its stop condition. When a scheduled turn runs a polling command, keep the command, arguments and order of inputs. Change only what schedules the next turn.

| Before | After |
| --- | --- |
| 4. Verify each component against its baseline via image diff on the matching surface via the control skill. A nonzero diff is a fail. Investigate the pixel delta. `/loop` per component until the diff is zero. | 4. Verify each component against its baseline via image diff on the matching surface via the control skill. A nonzero diff is a fail. Investigate the pixel delta. Schedule a `heartbeat` per component until the diff is zero. |
| On GitHub, watch the run with `scripts/watch-pr/watch-pr --queued-stack` under `/loop` until it reports `COMPLETE` at the ceiling. Pass the run's PR numbers, bottom-to-top, in `--stack-prs`, and pass the same list each time you restart the watcher. On Origin, re-read the current PR with `origin pr view <pr> --checks` each time `origin pr checks <pr> --watch` returns, until the ceiling reads merged. | On GitHub, watch the run with `scripts/watch-pr/watch-pr --queued-stack` on a `heartbeat` until it reports `COMPLETE` at the ceiling. Pass the run's PR numbers, bottom-to-top, in `--stack-prs`, and pass the same list each time you restart the watcher. On Origin, re-read the current PR with `origin pr view <pr> --checks` each time `origin pr checks <pr> --watch` returns, until the ceiling reads merged. |

### Carry context into each turn

When a playbook describes a scheduled tick without naming `/loop`, refer to the `heartbeat` prompt. Keep the instructions and references that each turn needs.

| Before | After |
| --- | --- |
| Stop when each PR is verified and green at its current head, then hand the PRs to the operator. After the handoff, nobody pushes without the operator's go. Every loop tick prompt names this file, so each tick sees the no-merge rule. | Stop when each PR is verified and green at its current head, then hand the PRs to the operator. After the handoff, nobody pushes without the operator's go. Every `heartbeat` prompt names this file, so each tick sees the no-merge rule. |

### Explain when an overnight task is done

In help text and sample prompts such as those in `poteto-help`, give the `heartbeat` prompt the same completion check. Keep any separate instructions for a stalled task. Remove links to guidance that applies only to Cursor's `/loop`.

| Before | After |
| --- | --- |
| \| An overnight run moved but finished nothing \| `/loop` needs a check that can pass or fail, not a duration. See \[guide page 7](../../docs/guide/07-overnight.md). \| | \| An overnight run moved but finished nothing \| Give the `heartbeat` prompt a pass or fail condition. A duration alone cannot tell you when the job is done. \| |
| - `/poteto-mode im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't ask me before committing. /loop until done. if you're truly stuck after a few hours, stop and write up why.` | - `/poteto-mode im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't ask me before committing. schedule a heartbeat until done. if you're truly stuck after a few hours, stop and write up why.` |

<details>
<summary>Example from a prompting guide</summary>

| Before | After |
| --- | --- |
| - Say "im going to bed" or "im stepping away" so the agent stops asking.<br>- Write done as checks every iteration can run, and give `/loop` that predicate.<br>- Ask for a fresh worktree off a named base. | - Say "im going to bed" or "im stepping away" so the agent stops asking.<br>- Write done as checks every iteration can run, and give the `heartbeat` prompt that predicate.<br>- Ask for a fresh worktree off a named base. |

</details>

### Describe platform features

Remove claims that list `/loop` as a Cursor feature. Keep unrelated compatibility notes. If a list item only identifies `/loop` and `/create-skill` as Cursor built-ins, remove the item.

| Before | After |
| --- | --- |
| Other tools can read the skills, because they use the Agent Skills format. But most workflow skills, including `/poteto-mode`, `/how`, and `/teach`, spawn Cursor subagents, some with per-role models, and Custom Modes and `/loop` are Cursor features, so those parts may not work there. | Other tools can read the skills, because they use the Agent Skills format. But most workflow skills, including `/poteto-mode`, `/how`, and `/teach`, spawn Cursor subagents, some with per-role models, and Custom Modes are a Cursor feature, so those parts may not work there. |
| - `/deslop`, `control-cli`, and `control-ui` ship in the `cursor-team-kit` plugin.<br>- `/loop` and `/create-skill` are Cursor built-ins.<br>- pstack has no `/orchestrate` skill. If the slash menu shows `/orchestrate`, another plugin provides it. | - `/deslop`, `control-cli`, and `control-ui` ship in the `cursor-team-kit` plugin.<br>- pstack has no `/orchestrate` skill. If the slash menu shows `/orchestrate`, another plugin provides it. |

## Adapt the wake mechanism and thread settings

Replace step 2 of `poteto-mode/playbooks/autonomous-run.md` with the following paragraph.

> For an event such as a CI result, a merge or a ref update, schedule a `heartbeat` at a long interval. Otherwise, set a fixed interval based on when the result is worth checking again. Pick each subagent's reasoning level for the job, per the Subagents section.

Add this instruction once in the Subagents section of `poteto-mode/SKILL.md`.

> Schedule each `heartbeat` in the current thread. Include the playbook's stop condition in the prompt and delete the heartbeat when the condition holds.

Omit `make-bot-ui/` and its help row. That skill requires an event to start a turn.
