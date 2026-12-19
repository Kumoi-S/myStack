# Verify the worktree audit

Compare the submitted input and result trees. Only the cleanup playbook and audit script may differ. Run [`check-authority`](../../../.agents/skills/check-authority/SKILL.md) on both IDs. Check that the script remains executable.

Run `bash -n` on the candidate script. With Bash, Git and jq on PATH, exercise the candidate script in isolated fixtures derived from the cases below. Check the expected results against the stage rules independently of the test code. Do not prune worktrees or read private chats.

- Check the report skips the main worktree and warns about a path with a tab. Paths with spaces and similar names must keep separate histories. Compare known dates, no match, and unknown history. Include a partial recent match and the boundary between four and five whole days.
- Check absent, malformed, duplicate and unmatched input cannot yield `safe` for the affected path. Include a fractional second beyond floating-point precision, an extra field and a malformed row after a recent match.
- Test tracked work, an open or draft PR after a closed PR for the same branch, a merged branch and an unmerged branch. Check the base selection and size order.
- Trace an active thread in the main checkout that touches a sibling and an archived thread in that sibling. Check host and repository filtering, path boundaries, the newest timestamp, both pagination levels and incomplete coverage. Compare the playbook with the Desktop tool schemas and the shell interface. Confirm the playbook holds uncertain cases and checks pinned chats before cleanup.

Record the tree IDs, test results and limits of the evidence. Distinguish simulated activity from live history.
