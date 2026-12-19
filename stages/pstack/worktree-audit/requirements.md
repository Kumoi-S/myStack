# Check for worktree use before cleanup

Start with the verified tree from the release. Copy it with its Git modes. Change only `skills/poteto-mode/playbooks/worktree-cleanup.md` and `skills/poteto-mode/scripts/worktree-audit.sh`. The Desktop agent checks Codex activity. The script reports cleanup candidates. Running this stage never removes a worktree.

## Collect activity in the playbook

1. Get the repository's paths from `git worktree list --porcelain -z`. Skip the main worktree in the report. Include threads based there when checking activity in linked worktrees.
2. Page through `list_threads` in history mode for both active and archived threads. Limit reads to this repository on the current host. Include CLI and subagent activity. Read the matching threads with `read_thread`, including outputs, all turn and item pages and up to 20,000 characters per item.
3. Match a thread's working directory or a tool's resolved path to a worktree root or a descendant. Compare path components after normalizing separators. Convert each matching thread's update time to whole Unix seconds before comparing times. Keep the newest value for each worktree. Use the exact path Git returned as the key.
4. Mark coverage complete only if the full search succeeded. If a source, page, path or timestamp cannot be checked, or content is truncated, mark all affected worktrees incomplete. Keep any known matches.

## Pass the evidence to the script

Add `--activity` to read tab-separated rows from standard input without a header. Each row has three fields in order.

1. The exact worktree path from Git
2. The latest update in positive Unix seconds, using decimal digits only, or `-` for no observed match
3. `complete` or `incomplete`

Show how to send the rows with `printf`. Pass no chat text or thread IDs. Remove the Cursor transcript scan.

Keep the repo and base arguments, size order, Git and PR columns and buckets. Show `COVERAGE` next to `LAST_CHAT`. Never split a path on spaces. Hold paths that cannot fit on one tab-separated line.

Treat absent input, missing rows and invalid data as incomplete. Reject future times and fractional seconds before doing arithmetic. For duplicates, keep the latest valid time and mark coverage incomplete. A malformed row must never erase a known match. If its path is unknown, mark all rows incomplete.

- Hold tracked work first and an open or draft PR second. Check all PRs returned for the branch, even when a closed PR appears first.
- A known match aged zero through four whole days calls for `verify-recent-chat`, even with partial coverage.
- Otherwise, incomplete coverage requires `review`. Only complete coverage can reach the original merge or PR test for `safe`.

Keep the existing skill references, the confirmed worker role and the decision on uncommitted changes. Cross-check pinned and active work with the user and the sidebar. Verify the merge and PR state before cleanup. A bucket alone never authorizes removal. Hold unresolved cases and report why.
