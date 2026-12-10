# Codex `heartbeat`

Replace scheduled Cursor `/loop` runs with a Codex desktop [`heartbeat`](https://github.com/openai/codex/issues/22551) in the same thread. Keep the original work, waits, and stop rules. Do not port event wake.

| File | Cursor | Codex |
| --- | --- | --- |
| `poteto-mode/playbooks/autopilot-full.md` | `/loop 1h` | Hourly `heartbeat` |
| `poteto-mode/playbooks/autopilot-stack.md` | Name this playbook in each `/loop` prompt | Name this playbook in each `heartbeat` prompt |
| `poteto-mode/playbooks/shipping.md` | Run `watch-pr --queued-stack` under `/loop` | Replace `/loop` only. Keep the watcher, the same bottom-to-top `--stack-prs` list, and its `COMPLETE` result |
| `poteto-mode/playbooks/autonomous-run.md` | Use a fixed timer when there is no event to watch. Use a long fallback timer with the event watcher | Use a fixed-interval `heartbeat` in the first case. Keep only the long fallback timer as a `heartbeat` in the second |
| `poteto-mode/playbooks/hillclimb.md` | Borrow the Autonomous run wake rule for unattended work | Borrow the adapted wake rule only |
| `poteto-mode/playbooks/bug-fix.md` | Use `/loop` for a long or stubborn diagnosis | Use `heartbeat` for the same diagnosis |
| `poteto-mode/playbooks/visual-parity.md` | Use `/loop` per component until the pixel diff is zero | Use `heartbeat` per component until the pixel diff is zero |
| `poteto-help/SKILL.md` | `/loop` help and overnight advice | Explain `heartbeat` in place of `/loop`. Keep the advice to give a condition that can pass or fail |
| `poteto-help/references/prompting.md`, `poteto-help/references/recipes.md` | `/loop` and `/loop until done` examples | Use `heartbeat` in the examples. Keep the original completion conditions |
| `make-bot-ui/`, `poteto-help/SKILL.md` | The webhook Skill and its help entry | Remove both |
