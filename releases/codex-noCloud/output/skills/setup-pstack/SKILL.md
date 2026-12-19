---
name: setup-pstack
disable-model-invocation: true
description: Configure pstack's per-role models by showing the complete role table and saving the user's final edits to the Codex user configuration
---

# Setup pstack models

Configure the pstack role table in the user's `$CODEX_HOME/AGENTS.md`. This skill owns the user-level role table. It does not edit individual skills, dispatch workers, or run a release

## Load the table

1. Detect the model IDs and reasoning levels available to the current caller. For local CLI workers, also check `codex debug models` when available. Keep provider prefixes and exact effort names
2. Read the marked `pstack-models` block in `$CODEX_HOME/AGENTS.md`, defaulting to `~/.codex/AGENTS.md` when `CODEX_HOME` is unset
3. If the block is absent, start from the role table below. If the block exists, show its role lines as the starting table. Treat `auto` and `inherit-parent` as explicit choices that use the parent model
4. Stop before writing if the markers are malformed or duplicated. Preserve all content outside one well-formed block

The starting role table is:

```text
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

This table is a starting proposal. It is not a claim that every listed model is available in the current session

## Edit the table

Show the complete table with each role's purpose, current model choices and available alternatives. Ask one plain question in the user's language. Let the user accept the table, change models, change any effort by any number of levels, apply different changes to different roles, or edit selected rows

Apply the user's requested edits once to the displayed table. A whole-table adjustment and per-role adjustments may use different model choices and any number of effort levels. Treat `auto` and `inherit-parent` as editable values, but never change an alias or probe its inheritance without the user's request. Do not save a budget label and do not recalculate choices on a later run

When the user edits rows, use the user's final values directly. Keep panel order and repeated entries. Each panel entry counts as one seat. A race or comparison may name a model for one arm without changing the role table

Use these role meanings when explaining the table

- Code roles cover features and refactoring, bug fixes, performance issues and measured optimization
- `judgment and prose` covers analysis and writing
- `arena runners` covers competing solutions
- `arena cross-judge pool` covers independent scoring
- `swarm workers` covers local work and routine helpers
- `interrogate reviewers` covers independent defect finding

## Validate and save

Before writing, validate the complete proposal

- Every real model and effort is available to the caller or is explicitly marked for the user to choose
- `auto` and `inherit-parent` are valid aliases and are not probed for inheritance
- No model is silently replaced by a different vendor or family
- Panel seat counts, repeated entries and judge independence remain valid
- Every role has a final value, including roles the user removed from the current block

Show the full final table and ask for confirmation. Recheck `$CODEX_HOME/AGENTS.md` immediately before writing. Replace only the single marked block, preserve all bytes outside it, and remove any old `# budget` line from the block. Write the final role lines with `# defaults: 3` as the schema marker. Do not add a global skill search path

Read the block back after writing and compare the role lines with the confirmed table. Report the destination and any difference. On cancellation, silence, invalid choices or a changed file without fresh confirmation, leave the file untouched
