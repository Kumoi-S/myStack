# Codex `heartbeat`

A Codex desktop [`heartbeat`](https://github.com/openai/codex/issues/22551) starts a new turn in the same thread on a schedule. Use it to replace scheduled Cursor `/loop` runs. Keep waits within a turn. Do not replace event watches with another event trigger.

| File | Cursor | Codex |
| --- | --- | --- |
| `poteto-mode/playbooks/autopilot-full.md` | `/loop 1h` | `heartbeat` every hour |
| `poteto-mode/playbooks/autopilot-stack.md` | Name this playbook in each `/loop` prompt | Name this playbook in the `heartbeat` prompt |
| `poteto-mode/playbooks/shipping.md` | Run `watch-pr --queued-stack` under `/loop` until `COMPLETE` | On each `heartbeat`, check the same PRs once with `gh pr view --json state,baseRefName`. Stop when all have merged into trunk |
| `poteto-mode/playbooks/autonomous-run.md` | Use an event watcher with a timer as backup, or use a timer alone | Use a scheduled `heartbeat` for both cases. Check the original done condition on each run. An event does not start a turn |
| `poteto-mode/playbooks/hillclimb.md` | Use the Autonomous run wake rule, not its stop rule | Use the Autonomous run `heartbeat`. Keep the Hillclimb stop rule |
| `poteto-mode/playbooks/bug-fix.md` | Use `/loop` to continue a long diagnosis | Use `heartbeat` to continue the same diagnosis in a later turn. Stop when runtime evidence confirms the cause |
| `poteto-mode/playbooks/visual-parity.md` | Run `/loop` for each component until the pixel diff is zero | Use `heartbeat` to continue work on the same component. Compare it with the same baseline on the same surface. Stop the component's `heartbeat` when the pixel diff is zero |
| `poteto-help/SKILL.md` | `/loop` help and overnight advice | Explain how to schedule a `heartbeat` in the current thread and when to stop it |
| `poteto-help/references/prompting.md`, `poteto-help/references/recipes.md` | `/loop` and `/loop until done` examples | Ask Codex for a `heartbeat`. Include the interval and the done condition |
| `make-bot-ui/`, `poteto-help/SKILL.md` | The webhook Skill and its help entry | Remove both |
