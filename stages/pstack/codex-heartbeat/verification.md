# Acceptance criteria

- The diff contains only the replacements and removals in `requirements.md`.
- The scheduled `heartbeat` starts a new turn in the same thread. The adaptation keeps in-turn waits and the original stop rules. It does not port event wake.
- Files that remain keep their executable bits.
