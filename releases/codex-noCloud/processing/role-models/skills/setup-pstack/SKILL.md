---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget. Detects your available models and writes an always-applied rule that overrides the skill defaults. Use for $setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
disable-model-invocation: true
---

# Setup pstack

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.

Set the pstack roles in the global instructions at `$CODEX_HOME/AGENTS.md`. If `CODEX_HOME` is unset, use `~/.codex`. Work in memory until the user confirms the whole proposal.

## Steps

### 1. Detect available models

List the model IDs and reasoning levels available to a `Task` subagent in this session. For Magpie routes, get the service URL from `magpie status --json`. Read only `id` and `reasoning_levels` from its `/v1/models` catalog. Keep native and routed IDs distinct. Check the exact ID and level against the caller. For local workers also check `codex debug models`. If detection fails, ask for the available IDs and levels after the budget question.

`inherit-parent` and `auto` are always valid aliases. Keep the subagent type and omit model and effort. Do not test inheritance. A separate CLI process needs the actual model and effort before launch.

### 2. Load current state

Read the global file. Stop if the markers shown in step 5 are malformed or repeated. Keep everything outside the block, including RTK. Start with the defaults table in `setup-pstack`, located by its purpose with the current step number as a cross-check for an absent block or a missing role. Keep existing overrides, aliases and list order. Drop retired roles from the proposal and tell the user which ones.

Only if the block is absent, check for `# roles-confirmed: 1` in `$CODEX_HOME/pstack-models.md`. If present, offer to import its budget and Base choices when asking about the budget. Import only on request. Leave that file intact.

### 3. Budget, map, and confirm

Ask one plain question per chat turn in the user's language. Use chat only. End the turn and wait for the reply. Skip questions already answered. On cancellation or silence, write nothing.

**(a) Ask for a budget.** Name the current budget if set. Otherwise say that `large` matches the defaults. Offer these choices first.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Use the ladder `xhigh` → `high` → `medium` → `low`. Keep the starting effort for `large`, lower it one step for `medium` and two for `small`. Stop at `low`. Apply this once to each explicit choice, including each panel seat. Split at the last hyphen only. Only `opencode-go/deepseek-v4.1-flash` and `opencode-go/glm-5.3` spell the top step `max`. No role runs above `xhigh`.

Use each default's own starting effort. Keep saved efforts when the budget stays the same. When it changes, recompute defaults from step 5. Keep user overrides and adjust their saved effort by the difference between budgets. Ask about any unclear starting level. Apply the selected budget once to imported Base values. If a change cannot be reversed because a level was rounded or reached the floor, ask for the intended starting level. Leave aliases alone.

For a deleted role, use its default at the current budget. If the target is unavailable, use the highest supported effort at or below it in the same family as defined in `$arena` Phase A. Show every adjustment. If none qualifies, ask for a choice. Never switch vendors silently.

**(c) Show the roles and confirm.** Show one table with each role, its job and the proposed choices. Use full names without shorthand. Mark unavailable entries as needing a choice. Use the four code roles for features and refactoring, bug fixes, performance issues and measured optimization. Use judgment and prose for analysis and writing, runners for competing solutions, judges for independent scoring, swarm workers for local work and verification, and reviewers for finding defects.

Below the table, list available IDs, vendors, reasoning levels, local worker restrictions and the two aliases. Explain that each runner or reviewer entry starts one subagent, including repeats and aliases. Each list needs at least two seats. Multi-model reviews need two distinct models. The judge pool is ordered. Supply at least one explicit choice. Only the first eligible judge from another vendor than the parent runs. Aliases cannot judge. A race or comparison can name a model for each arm.

Ask about one unresolved choice at a time. After validation, show the destination and the whole proposal. Ask whether to save it or change a role. After any edit, validate and show the full proposal again for fresh confirmation.

### 4. Validate

Check every explicit choice against step 1 and the effort ceiling. Reject unsupported levels such as `max` for Astra. If an entry needs repair, return to step 3. Do not write without explicit confirmation.

### 5. Write the rule

Recheck the file for concurrent edits before writing. If it changed, reload it and reconfirm the updated proposal. Create the file if absent. Append the block if missing or replace only the single marked block. Preserve every byte outside it. Use the confirmed budget, its label and the resulting efforts. The defaults are:

````markdown
<!-- pstack-models:begin -->
Use these model choices for pstack roles only.

```text
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` uses the parent chat model. Each alias in a panel list counts as one seat.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: gpt-6.3-astra-xhigh
bug-fix: gpt-6.3-astra-xhigh
perf-issue: gpt-6.3-astra-xhigh
hillclimb: gpt-6.3-astra-xhigh
judgment and prose: gpt-6.3-astra-xhigh
arena runners: gpt-6.2-sol-high, opencode-go/deepseek-v4.1-flash-max, opencode-go/grok-4.7-high
arena cross-judge pool: opencode-go/glm-5.3-max, gpt-6.3-astra-xhigh
swarm workers: gpt-6.3-astra-high
interrogate reviewers: gpt-6.3-astra-high, gpt-6.2-sol-high, opencode-go/deepseek-v4.1-flash-max
```
<!-- pstack-models:end -->
````

### 6. Confirm

Read back the saved block and compare it with the confirmed proposal. Report any mismatch. Tell the user the settings apply to new sessions. Re-running this skill updates them.
