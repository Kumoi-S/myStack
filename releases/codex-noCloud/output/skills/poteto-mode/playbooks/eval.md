### Eval

**You own the experiment design. Plan, blind, run, synthesize.**

**Non-negotiables for blinding:**

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, or `arena` in any directory, file, or prompt the candidate sees.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Don't ask the candidate to list which skills, principles, or files they applied. Ask for design notes generally and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Don't tell the candidate other candidates exist.
- The judge can know it's judging but sees outputs by sanitized label only, never by model name.
- Comparing two variants: one judge scores both sets in a single pass on one scale, blind to which set each came from.

**Steps:**

1. **Frame.** State what variant is under test and what behavior counts as success. Write the rubric (3-6 concrete criteria) for the judge only. Hold it back from candidates.
2. **Set up sanitized environments.** Per-candidate working dir with the variant in place. Plant any context an organic task would have: a project skeleton, the skills the candidate would naturally read.
3. **Author one organic prompt.** What a user would type. No leakage of what's being measured.
4. **Spawn N parallel candidates on different models.** Before launch, check both lists as in `$arena` Phase A step 3. Resolve aliases and verify that each `arena runners` entry uses a distinct model. Check that a judge qualifies under step 5. If either check fails, pause for the user to revise the choices in `$setup-pstack`. Follow `$arena` Phase B. Give each entry the same prompt in its own sanitized directory. Use the confirmed `swarm workers` choice for any agent that only dispatches, polls or packs results.
5. **Spawn one blinded judge** from `arena cross-judge pool`. Use the first pair whose vendor differs from the parent's and whose model family differs from every candidate's. If none qualifies or you cannot verify independence, pause for a choice in `$setup-pstack`. The `$arena` Phase C skip does not apply. Show the judge only the rubric and outputs by sanitized label, never a model name.
6. **Verify the chain from thread history.** Call `list_threads` with `mode: "history"`, `source: "codex"` and the current `hostId`. Search active and archived threads separately with `archived: false` and `archived: true`. In each search, pass each `nextCursor` as `cursor` until you reach the last page. Filter by workspace before reading.
   - Read each candidate's thread with `read_thread`. Pass its `threadId`, the same `hostId`, `includeTurns: true`, `includeOutputs: true` and `maxOutputCharsPerItem: 20000`. On each turn page, follow every `nextItemCursor` as `itemCursor` before passing `nextCursor` as `cursor` for the next turn page. Treat any item that remains truncated as incomplete evidence.
   - Look at which files each candidate actually opened. Grade chain-following from the files it really read plus the shape of the code, never from the candidate's own claims.
7. **Read every candidate output yourself** end to end. Compare to the judge's verdict. Disagreement means a model is biased or the rubric is ambiguous. Synthesize.

**Reply:** variant under test, rubric, per-candidate notes, judge's verdict, your synthesis, and a recommendation for whether to promote the variant.
