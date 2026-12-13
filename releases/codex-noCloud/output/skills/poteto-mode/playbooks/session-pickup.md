### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Locate the prior trail. Look for a thread in the active workspace returned by `list_threads` with `mode: "history"`, the project's worker record under `.agents/workers/` in the coordinating checkout, or a pushed branch. For a local worker, follow the record path from the handoff and use [local recovery](../../swarm/SKILL.md#launch-and-recovery) if the worktree is gone.
   For chat history, search active (`archived: false`) and archived (`archived: true`) threads separately. Filter by the active workspace before reading. Call `read_thread` with the matching `threadId`. Set `includeOutputs: true` and `maxOutputCharsPerItem: 20000`. Use `cursor` for turn pages and `itemCursor` for item pages. Treat truncated output as incomplete evidence. Read the metadata overview and last messages first, then scan back for the decision points. Parse a long transcript in a subagent and keep the reduced timeline in the main thread (`$principle-guard-the-context-window`). Use the resolved `judgment and prose` choice for this analysis.
   For a compaction checkpoint, read `<os.tmpdir>/<slug>-resume.md` in the operating system's temporary directory. If the prior run kept a decision log, follow the path in the handoff. Read and append to that same file. Resolve `.agents/` paths from the target checkout root. The default is `.agents/decisions.tsv`, or `.agents/audit/<task-slug>.tsv` for concurrent efforts. Hillclimb uses `.agents/decision.tsv`.
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. The prior trail is authoritative input. Resist the bias to re-derive it.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. A "let me verify from scratch" pass means you're treating the trail as untrustworthy when it's authoritative.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, or postmortem a failed run. The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (`$principle-prove-it-works`). A passing prior self-report is not the proof.

**Reply:** where the prior agent stopped, what you inherited vs redid (ideally nothing redone), the resume point, and the outcome.
