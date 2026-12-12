---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for $arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
disable-model-invocation: true
---

# Arena

Open a checklist in chat with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. At the first role lookup each session, read `$CODEX_HOME/pstack-models.md`. `$CODEX_HOME` defaults to `~/.codex`. Get `arena runners` and `arena cross-judge pool` from that file. Apply the [dispatch checks](../poteto-mode/SKILL.md#subagents) to both lists before fan-out. If either list is missing, unconfirmed or unavailable, stop and point to `$setup-pstack`. Keep one runner per entry in order, at least two. Repeated choices and explicit parent aliases each count as a seat.
4. Give each candidate its own output location (a git worktree where possible, otherwise `<os.tmpdir>/arena-<slug>/candidate-<n>/` under the operating system's temporary directory), per `$principle-separate-before-serializing-shared-state`.

## Phase B: Fan out

Launch all N runners in one message. Pass each confirmed `Run` pair unchanged to `spawn_agent`. For an explicit `auto` or `inherit-parent`, keep the agent type. Leave the model and effort unset only if the runner will inherit both from the parent. Otherwise pass the parent's actual pair. Stop if you cannot verify or use that pair. Give each runner the task, the path to the shared grounding and its own output path. Ask for the artifact and a short rationale naming the alternatives it considered and rejected.

If a launched candidate produces no output, proceed with N-1 and note the dropout. A rejected model or effort is a setup error. Stop and point to `$setup-pstack`.

## Phase C: Cross-judge

After Phase B, check the confirmed `arena cross-judge pool` in order. Compare the actual model vendors with the parent's vendor. Use the first pair you can verify is from another vendor. Never use a parent alias or a same-vendor judge. If the pool is valid but you cannot establish an independent vendor, skip the judge and say why. A missing or rejected choice blocks dispatch and requires `$setup-pstack`.

Use `spawn_agent` to launch one read-only judge with that pair unchanged. While you read in Phase D, the judge scores each candidate by path label against each rubric criterion and recommends a base.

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
