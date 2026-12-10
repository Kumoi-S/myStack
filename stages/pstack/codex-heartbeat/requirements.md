# Codex `heartbeat`

Make the replacements below. Leave the rest of each file unchanged. Do not port event wake.

| File | Find | Replace with |
| --- | --- | --- |
| `poteto-mode/playbooks/autopilot-full.md` | arm `/loop 1h` | schedule an hourly `heartbeat` |
| `poteto-mode/playbooks/autopilot-stack.md` | Every loop tick prompt | Every `heartbeat` prompt |
| `poteto-mode/playbooks/shipping.md` | under `/loop` until it reports `COMPLETE` at the ceiling | under a `heartbeat` until it reports `COMPLETE` at the ceiling |
| `poteto-mode/playbooks/bug-fix.md` | with Cursor's `/loop` command | with a `heartbeat` |
| `poteto-mode/playbooks/visual-parity.md` | `/loop` per component until the diff is zero. | Schedule a `heartbeat` per component until the diff is zero. |
| `poteto-help/SKILL.md` | Custom Modes and `/loop` are Cursor features | Custom Modes are a Cursor feature |
| `poteto-help/SKILL.md` | `/loop` and `/create-skill` are Cursor built-ins. | `/create-skill` is a Cursor built-in. Codex desktop uses a [`heartbeat`](https://github.com/openai/codex/issues/22551) to start a new turn in the same thread on a schedule. |
| `poteto-help/SKILL.md` | `/loop` needs a check that can pass or fail, not a duration. | A `heartbeat` needs a check that can pass or fail, not a duration. |
| `poteto-help/references/prompting.md` | give `/loop` that predicate | give the `heartbeat` that predicate |
| `poteto-help/references/recipes.md` | /loop until done. | schedule a heartbeat until done. |

In `poteto-mode/playbooks/autonomous-run.md`, replace step 2 with:

> Use a fixed-interval `heartbeat` sized to when the result is worth re-checking. If there is an event to watch, use only the long time-based fallback. Pick each subagent's reasoning level for the job, per the Subagents section.

Leave `poteto-mode/playbooks/hillclimb.md` unchanged. It already refers to the Autonomous run wake mechanism.

Remove `make-bot-ui/` and its row in `poteto-help/SKILL.md`.
