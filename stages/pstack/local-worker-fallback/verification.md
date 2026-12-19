# Local worker criteria

- Match the input's dispatch and recovery paths to local equivalents. Check that required session evidence stays within project scope and that missing evidence is reported. Other skill calls, scheduling, PR rules and executable bits match the input.
- A temporary Git repository shows two concurrent Codex CLI sessions. One reads a non-default commit. The other writes in its own worktree. Both report the requested SHA. The original checkout stays clean.
- The worker record links a session ID to its starting SHA, branch, worktree, last saved commit, result, completion event and exit status. A replacement can recover the saved result with the original worktree offline. A missing required result blocks acceptance even on exit 0.
- An independent verifier exercises the same user path on parent and head. Owner output and CI alone cannot unlock a merge. Missing runtime evidence blocks acceptance.

The evidence includes the CLI commands and results, simulated PR decisions and a [Git mode comparison](../../../.agents/skills/check-authority/SKILL.md).
