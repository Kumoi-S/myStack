# Schedule the next turn in Codex

Change scheduled waits only. Paths start at `skills/`.

| File | Find | Replace with |
| --- | --- | --- |
| `poteto-mode/playbooks/autopilot-full.md` | arm `/loop 1h` | schedule an hourly `heartbeat` |
| `poteto-mode/playbooks/autopilot-stack.md` | Every loop tick prompt | Every `heartbeat` prompt |
| `poteto-mode/playbooks/shipping.md` | under `/loop` until it reports `COMPLETE` at the ceiling | on a `heartbeat` until it reports `COMPLETE` at the ceiling |
| `poteto-mode/playbooks/bug-fix.md` | with Cursor's `/loop` command | with a `heartbeat` |
| `poteto-mode/playbooks/visual-parity.md` | `/loop` per component until the diff is zero. | Schedule a `heartbeat` per component until the diff is zero. |
| `poteto-help/SKILL.md` | Custom Modes and `/loop` are Cursor features | Custom Modes are a Cursor feature |
| `poteto-help/SKILL.md` | `/loop` and `/create-skill` are Cursor built-ins. | Delete this list item. |
| `poteto-help/SKILL.md` | `/loop` needs a check that can pass or fail, not a duration. See [guide page 7](../../docs/guide/07-overnight.md). | Give the `heartbeat` prompt a pass or fail condition. A duration alone cannot tell you when the job is done. |
| `poteto-help/references/prompting.md` | give `/loop` that predicate | give the `heartbeat` prompt that predicate |
| `poteto-help/references/recipes.md` | /loop until done. | schedule a heartbeat until done. |

Replace step 2 of `poteto-mode/playbooks/autonomous-run.md` with the following paragraph.

> For an event such as a CI result, a merge or a ref update, schedule a `heartbeat` at a long interval. Otherwise, set a fixed interval based on when the result is worth checking again. Pick each subagent's reasoning level for the job, per the Subagents section.

Add this instruction once in the Subagents section of `poteto-mode/SKILL.md`.

> Schedule each `heartbeat` in the current thread. Include the playbook's stop condition in the prompt and delete the heartbeat when the condition holds.

Omit `make-bot-ui/` and its help row. That skill requires an event to start a turn.
