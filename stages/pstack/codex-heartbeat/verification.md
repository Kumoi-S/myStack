# Acceptance criteria

- The scheduled calls match the mapping table. Each `heartbeat` targets the same thread. The playbooks keep waits that occur within a turn.
- The playbooks keep their original stop conditions. Shipping stops only after the same set of PRs has merged into trunk. Stack hands verified PRs with green CI on their current heads to the operator. It does not merge them.
- The mapped workflows do not use `/loop`, a `/heartbeat` command, or an event watcher. The release has no `make-bot-ui` Skill or help entry.
- Files that remain keep their executable bits.
