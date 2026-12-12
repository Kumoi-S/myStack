### Worktree and simulator cleanup

#### Check Codex activity in Desktop

1. Record `df -h /`. Set `repo` to the repository path. Get paths from `git -C "$repo" worktree list --porcelain -z` (`$principle-encode-lessons-in-structure`). Read each NUL-delimited `worktree` field as one path. Include the first path (main) in the search. Report only linked worktrees.
2. Call `list_threads` with `mode: "history"`, `source: "codex"` and the current `hostId`. Search twice, with `archived: false` and `archived: true`. In each search, pass each `nextCursor` as `cursor` until it ends. Filter the results to this host and repository before reading. Include main, linked worktrees, CLI sessions and subagents.
3. Call `read_thread` for each matching `threadId` with the same `hostId`, `includeTurns: true`, `includeOutputs: true` and `maxOutputCharsPerItem: 20000`. Follow each `nextItemCursor` as `itemCursor` until all items are read. Then pass the turn page's `nextCursor` as `cursor`. Repeat for every turn page.
4. Check `thread.cwd` and paths in tool calls and outputs. Resolve relative paths against the tool's working directory. Normalize separators and compare whole path components. Count the root and its descendants. A tool run from main can touch a sibling. A match for `fix-old` does not count for `fix`.
5. Convert each matching thread's `updatedAt` to whole Unix seconds before comparing times. Keep the newest value per worktree. Mark coverage `complete` only after the full search succeeds. If a source, page, path or timestamp is uncertain, or content is truncated, mark affected worktrees `incomplete`. Mark all if the scope is unclear. Keep known matches.

#### Run the audit

Send one tab-separated row per linked worktree without a header. Use Git's exact path, then `last_ts` (positive Unix seconds in decimal digits or `-` for no observed match), then `complete` or `incomplete`. Hold paths with tabs or line breaks. Pass no chat text or thread IDs.

For two worktrees, set `first_path`, `first_ts` and `first_coverage` to the values collected for the first. Use `second_path`, `second_ts` and `second_coverage` for the second. Repeat the three arguments for each actual linked worktree. Set `base` to the PR target ref and run the audit (`$principle-build-the-lever`).

```sh
printf '%s\t%s\t%s\n' "$first_path" "$first_ts" "$first_coverage" \
  "$second_path" "$second_ts" "$second_coverage" |
  scripts/worktree-audit.sh --activity -b "$base" "$repo"
```

Omit `-b` (or `--base`) to try `origin/HEAD`, `origin/main`, then `origin/master`. The report lists the largest worktrees first. Read `LAST_CHAT` with `COVERAGE`. A dash means no known match.

#### Check before removal

- Every bucket is advisory. `safe` proves neither a merge nor the PR state. Check both against the current target and PR records (`$principle-prove-it-works`). Hold open or draft PRs.
- Check the user's instructions and sidebar for pinned and active chats. Hold every path they use, including sibling worktrees. For example, a pinned chat can run `$arena` in a sibling.
- Use the confirmed `swarm workers` role for `verify-recent-chat` rows and uncertain use (`$principle-guard-the-context-window`). A match under five days old warrants a check even with partial coverage. Hold incomplete histories, skipped paths and all unresolved cases.
- For `wip:N`, show the tracked changes. For `scratch:N`, name the untracked files. Get the user's decision on uncommitted work before removal.
- The audit removes nothing. During cleanup, use `git worktree remove "$path"` only for cleared paths the user authorized. Honor existing authorization for those paths. Hold failures. Re-list the worktrees and run `df -h /` again. Report space reclaimed, paths removed and a reason for each hold.

#### Simulators and other reclaimers

Simulators are usually the next-biggest win. `xcrun simctl --set testing delete all` (XCTestDevices clones), `xcrun simctl delete unavailable`, and `xcrun simctl runtime list` then `runtime delete <id>` for old runtimes. More when needed: Xcode `DerivedData` and `iOS DeviceSupport`, `~/Library/Application Support/Cursor` (`state.vscdb.backup`, and `snapshots/roots/<root>` where a `<root>` named for a folder you opened as a workspace balloons), package caches (pnpm, uv, brew, yarn). Clear only caches the user has not said to keep.
