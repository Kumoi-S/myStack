---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for $arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
disable-model-invocation: true
---

# Arena

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.

Open a todolist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Resolve `arena runners` and `arena cross-judge pool` from the global pstack block or their defaults. Apply the [dispatch checks](../poteto-mode/SKILL.md#subagents) to both lists before fan-out. Keep one runner per entry in order, at least two. Repeated choices and parent aliases each count as a seat. Use more seats for different design directions. Repeat a model for generation-heavy work. Identify the family by the longest known model prefix after removing the routing prefix for comparison only. Otherwise use the text before the first hyphen. Keep the full ID for dispatch.
4. Give each candidate its own output location (a git worktree where possible, otherwise `<os.tmpdir>/arena-<slug>/candidate-<n>/` under the operating system's temporary directory), per `$principle-separate-before-serializing-shared-state`.

## Phase B: Fan out

Spawn all N `Task` subagents in one message with `run_in_background: true`. Keep each seat's own effort. For `auto` or `inherit-parent`, keep the agent type and omit model and effort, including on retries. Give each runner the task, the path to the shared grounding and its own output path. Ask for the artifact and a short rationale naming the alternatives it considered and rejected.

If a launched candidate produces no output, proceed with N-1 and note the dropout. If a caller rejects a pair, follow the dispatch checks before retrying.

## Phase C: Cross-judge

After Phase B, check the `arena cross-judge pool` in order. Compare model vendors, not routing services. Use the first eligible judge from a different vendor than the parent. Never use a parent alias. If no judge qualifies, explain why and ask the user for another choice. Skip the judge when deterministic checks decide the evaluation, and record that it was skipped. When a judge is required, use the first eligible judge from another vendor than the parent.

Spawn one readonly `Task` judge with that pair. While you read in Phase D, the judge scores each candidate by path label against each rubric criterion and recommends a base.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per `$principle-laziness-protocol`.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per `$principle-redesign-from-first-principles`, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per `$principle-prove-it-works`. If verification finds a problem `$arena` missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.
