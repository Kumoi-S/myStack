# Heartbeat criteria

- A scheduled turn in Codex Desktop runs in the original thread, reads a state change made after scheduling and removes the heartbeat when the stop condition holds.
- The playbooks keep their intervals, in-turn waits and stop rules. Shipping keeps the same watcher, PR list and `COMPLETE` condition. Hillclimb inherits only the timer.
- The output has no event watcher or `make-bot-ui` entry. Other content and executable bits match the input.
