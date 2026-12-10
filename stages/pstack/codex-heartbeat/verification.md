# Acceptance criteria

- The scheduled calls match the mapping table and start a new turn in the same thread. In-turn waits are unchanged.
- The playbooks keep their original start and stop conditions. Autonomous run does not add a check on each wake. Shipping keeps the queued-stack watcher and stops at its original `COMPLETE` result. Stack hands verified PRs with green CI on their current heads to the operator. It does not merge them.
- The mapped workflows do not use `/loop`, a `/heartbeat` command, or an event watcher. The release has no `make-bot-ui` Skill or help entry.
- Files that remain keep their executable bits.
