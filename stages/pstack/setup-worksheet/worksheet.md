## Steps

Ask one question per turn in ordinary chat, in the user's language. End the turn and wait for the answer. Do not use a question tool, a poll or a code for a choice. Write model IDs and effort names in full. If the user already answered a question, use the answer.

### 1. Detect available models

Collect the models and efforts available to `{{caller}}`. For Magpie routes, use the URL from `magpie status --json` to read `id` and `reasoning_levels` from `/v1/models`. Check local workers against `codex debug models`. Keep native IDs separate from routed IDs. Offer only combinations supported by the relevant caller and service. If you cannot get the list, ask the user to paste it.

`auto` and `inherit-parent` always mean the parent model. For a subagent, omit both model and effort. Keep the agent type. Do not test inheritance or look up the aliases in a catalog.

### 2. Load current state

Read the pstack block in `$CODEX_HOME/AGENTS.md`. The default home is `~/.codex`. Start with the defaults in step 5. A saved line overrides its role. A deleted line restores that role's default. Keep the user's models, list order, repeats and aliases. Report retired roles before removing them. Treat the old `unlimited` budget as `large`.

If there is no block, start with step 5 even if a previous setup left `$CODEX_HOME/pstack-models.md`. If that file has `# roles-confirmed: 1`, mention that the user can bring those choices over. Only use its budget and Base values if requested. Leave the old file alone.

### 3. Budget, map and confirm

**Ask for a budget.** Name the saved budget if there is one. For a first run, ask the following question in the user's language. End the turn here.

> Which reasoning budget should pstack use?
>
> - `large` (default) keeps each role's effort. Most roles start at `xhigh`.
> - `medium` lowers each effort one step, from `xhigh` to `high` for most roles.
> - `small` lowers each effort two steps, from `xhigh` to `medium` for most roles.

**Apply it.** Use the four steps `xhigh → high → medium → low`. Stop at `low`. The ceiling is `xhigh`. For `opencode-go/deepseek-v4.1-flash` and `opencode-go/glm-5.3` only, pstack maps its `xhigh` step to `max` on the service. This adds no step. Offer only these four steps. Leave aliases alone.

Calculate each default seat from its own starting effort in step 5. If the target is unavailable, use the highest available effort in the same family at or below the target. Show any adjustment. If no option fits, ask for a replacement.

On a repeat run, keep saved efforts when the budget stays the same. When it changes, keep the chosen model and recompute from step 5 for that role and seat. For an extra seat or a custom effort, ask for its new effort if unclear. Never lower an already adjusted value a second time.

**Show the choices.** Show one table with each role, its job and the proposed models in order. Below it, list the available model IDs, vendors, supported efforts and local worker limits. Include `auto` and explain its alias. Give the user the full names they can copy.

- Each runner and reviewer entry starts one agent, including repeats and aliases. Each list needs at least two entries. Prefer different vendors for independent views. A multi-model review needs two distinct models.
- The judge pool needs at least one explicit model. Only the first judge from a different vendor than the parent runs. Compare model makers, regardless of routing service. Neither alias can judge. With no eligible judge, an ordinary arena skips scoring. A blind evaluation must wait for distinct candidates and an eligible judge from a different family than every candidate.
- `swarm workers` supplies the local worker model unless a race names a model for an arm.

### 4. Validate

Check each explicit model and effort against the available options. If a choice is missing, ambiguous or unavailable, explain one problem and ask one question about it. Keep the rest of the draft. Accept edits to several roles in one reply. Recheck after edits.

Include the resolved destination with the table in step 3. When all rows are valid, ask whether to save the table and end the turn. If the user requests changes, show the revised table before asking again. Without explicit confirmation, write nothing.

### 5. Confirm and save

Save only the block below in `$CODEX_HOME/AGENTS.md`. Use the confirmed values and the matching budget label, `large (xhigh)`, `medium (high)` or `small (medium)`. Each explicit value ends in a hyphen and the effort. Keep the rest of the ID intact. These are the defaults.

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

Create the file if absent. Append the block if missing. Otherwise replace just the marked block. Preserve all other content, including any RTK reference. Stop without writing if the markers are incomplete, repeated or out of order. If the file changed during setup, reread it and ask again before saving a changed proposal.

### 6. Confirm

Read back the block and compare it with the confirmed choices. Link the file and tell the user that the settings apply to new sessions. Run `$setup-pstack` again to change them.
