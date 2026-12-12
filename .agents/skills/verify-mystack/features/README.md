# myStack verification map

Use the [launch and doctor commands](../SKILL.md) from the repository root. Keep the same `$v`, `$rev`, `$id` and `$proof` for one run. Choose a new ID when you switch revisions or repeat a drive.

| Question | Drive | Separate checks |
| --- | --- | --- |
| [Does each stage use the recorded input?](trees.md) | `matt` or `pstack` | Review the stage evidence and delivery goals |
| [Can a skill run without a user choice?](skills.md) | Metadata in both release drives | Observe calls and first setup in isolation |
| [Can a scheduled turn or a worker finish?](runtime.md) | Desktop and Codex CLI | Check wake, recovery and the actual result |
| [Which worktrees need attention?](worktrees.md) | `audit` with simulated activity | Check Desktop coverage separately |
| [Can seven fresh Codex threads solve the tasks in a new private repository?](pr.md) | `doctor`, `threads`, `suite`, then `pr` | Require both sides of task 10. Report a local-only run separately |

Each drive covers only the entry points it exercises. Record a missing precondition and the blocked path. Keep each run's evidence under `.agents/verify-mystack/`. Never copy private content into a public verdict.
