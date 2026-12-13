# myStack verification map

Use the [launch and doctor commands](../SKILL.md) from the repository root. Keep the same `$v`, `$rev`, `$id` and `$proof` for one run. Choose a new ID when you switch revisions or repeat a drive.

| Question | Drive | Separate checks |
| --- | --- | --- |
| [Does each stage use the recorded input?](trees.md) | `matt` or `pstack` | Review the stage evidence and delivery goals |
| [Can a skill run without a user choice?](skills.md) | Metadata in both release drives | Observe calls and first setup in isolation |
| [Can a scheduled turn or a worker finish?](runtime.md) | Desktop and Codex CLI | Check wake, recovery and the actual result |
| [Which worktrees need attention?](worktrees.md) | `audit` with simulated activity | Check Desktop coverage separately |
| [Can pstack delegate and independently verify all seven tasks through a private PR?](pr.md) | `threads`, `suite`, `pr`, then `regressions` | Check v1 before creating a repository. Distinguish fresh and reused answers |

Each drive covers only the entry points it exercises. Record a missing precondition and the blocked path. Keep each run's evidence under `.agents/verify-mystack/`. Never copy private content into a public verdict.
