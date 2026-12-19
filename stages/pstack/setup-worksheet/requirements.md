# Adapt setup for Codex

As part of [role-models](../role-models/requirements.md), edit `skills/setup-pstack/SKILL.md` in the working copy of the local worker stage's result. Preserve the header, adapter, invocation policy, file modes and all upstream instructions outside the changes below. Leave tool names for the naming stage.

## Changes to upstream setup

- **Model detection.** Check model IDs and efforts against the caller. For Magpie routes, read `id` and `reasoning_levels` from `/v1/models` at the URL in `magpie status --json`. Keep native and routed IDs distinct. Check local workers against `codex debug models`. For `auto` and `inherit-parent`, keep the subagent type and omit model and effort without probing inheritance.
- **Saved choices.** Replace the Cursor rule with the global block below. Remove migrations for retired Cursor model names. Keep user overrides, aliases and list order. If the block is absent, offer to import the budget and Base values from `$CODEX_HOME/pstack-models.md` only if it has `# roles-confirmed: 1`. Import only on request and leave the file intact.
- **Conversation.** Replace question tools with one plain question per chat turn in the user's language. Wait for the reply. Skip questions already answered. Ask for the budget first. Then show each role, its job and proposed choices in one table, followed by available IDs, vendors, efforts, worker limits and `auto`. Use full names. Explain panel sizes and judge independence as in role-models.
- **Budget.** Keep the upstream four levels and same-family fallback. Replace Cursor's `-fast` rules and model examples with the defaults below. Only the two listed DeepSeek and GLM models use `max` for the `xhigh` step. Apply the budget to each seat's starting effort once. Keep saved efforts on a repeat run with the same budget. Show adjustments and resolve unclear choices one at a time.
- **Save.** Show the destination and the complete, validated table. Write only after explicit confirmation. Ask again after any edits. Read back the saved block and report any mismatch. Do not add a skill search path.

Omit the two optional project-verification offers after confirmation (currently steps 7 and 8) because setup configures models globally, while verification skills belong to individual projects. Locate these offers by their purpose, with the current step numbers as a cross-check.

## Global block

Replace the rule-writing step (currently step 5) and its frontmatter with a block in `$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`). Use `<!-- pstack-models:begin -->` and `<!-- pstack-models:end -->` around the pstack-only instructions and fenced role lines. Keep `# defaults: 3`, the budget label and the fallback for a deleted line. Locate this change by its purpose, with the current step number as a cross-check.

Create the file or append the block if absent. Replace only a single well-formed block. Preserve all other content, including RTK. Stop on malformed or duplicate markers. Recheck concurrent edits before writing and confirm any changed proposal again.

## Role defaults

```text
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

Have an independent verifier apply the [setup checks](verification.md) before adapting callers. Do not run setup on the user's profile during the build.
