### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Locate the prior trail in a thread, a worker record or a pushed branch.
   - For chat history, call `list_threads` with `mode: "history"`, `source: "codex"` and the current `hostId`. Search active and archived threads separately with `archived: false` and `archived: true`. In each search, pass each `nextCursor` as `cursor` until you reach the last page. Filter by workspace before reading.
   - Call `read_thread` with the matching `threadId`, the same `hostId`, `includeTurns: true`, `includeOutputs: true` and `maxOutputCharsPerItem: 20000`. On each turn page, follow every `nextItemCursor` as `itemCursor` before passing `nextCursor` as `cursor` for the next turn page. Treat any item that remains truncated as incomplete evidence.
   - Read the metadata overview and last messages first, then scan back for the decision points. For a long thread, have a subagent summarize the timeline with the confirmed `judgment and prose` choice. Keep the summary in the main thread (`$principle-guard-the-context-window`).
   - For a local worker, follow the handoff to its record under `.agents/workers/` in the coordinating checkout. Use [local recovery](../../swarm/SKILL.md#launch-and-recovery) if the worktree is gone.
   - For a compaction checkpoint, read `<os.tmpdir>/<slug>-resume.md` in the operating system's temporary directory. If the prior run kept a decision log, follow the path in the handoff. Read and append to that same file. Resolve `.agents/` paths from the target checkout root. The default is `.agents/decisions.tsv`, or `.agents/audit/<task-slug>.tsv` for concurrent efforts. Hillclimb uses `.agents/decision.tsv`.
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. The prior trail is authoritative input. Resist the bias to re-derive it.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. A "let me verify from scratch" pass means you're treating the trail as untrustworthy when it's authoritative.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, or postmortem a failed run. The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (`$principle-prove-it-works`). A passing prior self-report is not the proof.

**Reply:** where the prior agent stopped, what you inherited vs redid (ideally nothing redone), the resume point, and the outcome.
