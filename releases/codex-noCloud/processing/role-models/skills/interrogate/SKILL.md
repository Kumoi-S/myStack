---
name: interrogate
description: "Use for $interrogate, \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\". Adversaries try to break a change or design, and only findings proven by a run survive."
disable-model-invocation: true
---

# Interrogate

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. State the intent with `$in-your-own-words`, from the user's message, the commits, and the PR description. Ask the user when the intent is unclear.

## Fan out

Read `interrogate reviewers` from `~/.cursor/rules/pstack-models.mdc`. Apply the [dispatch checks](../poteto-mode/SKILL.md#subagents) to the full list. If the table is unconfirmed or any entry is missing, unavailable or rejected, stop and point to `$setup-pstack`.

Require at least two reviewer entries. For a multi-model review, also require at least two distinct models after resolving `auto` and `inherit-parent` to the parent model. Both aliases count as one model, as do different efforts on the same model. If either requirement fails or you cannot verify it, stop before dispatch and point to `$setup-pstack`.

Use `$arena` Phase A step 4 and Phase B with this list alone. Copy the scope's uncommitted changes into each worktree. Spawn one `generalPurpose` reviewer per entry in order, including repeats. Pass its saved `(model, effort)` pair. Only an explicit `auto` or `inherit-parent` inherits both parent settings. Give each reviewer the scope, the intent and this brief in place of the arena task and rationale.

> Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your own worktree. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## Verify

Verify each finding per `$arena` Phase F by rerunning its command. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause.

Skip `$arena` Phases C, D, and E. Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

## Output

- **Intent**: the restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped**: for each adversary, the count of dropped findings and why.
