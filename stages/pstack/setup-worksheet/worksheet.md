# Set up pstack

Give the user one worksheet and a list of available models in the same message. Use the user's language for the explanations and job names. Keep model IDs, effort names and aliases literal. Wait for a free-text reply. Do not send a budget poll, a sequence of questions or a menu of presets.

### 1. Read the saved choices

{{read}}

Start with an empty budget and nine empty choices if the file is absent or lacks the confirmation marker. Ignore legacy values. For a confirmed file, fill the worksheet with the saved budget and **Base** choices. Preserve order, repeats and aliases. Flag any missing or unavailable choices.

### 2. Show one worksheet

Tell the user to copy the table, fill the last column and send it back. They can also reply in ordinary language or name several jobs that share a choice. Keep all nine rows separate. A blank never means `auto`.

Show this table in a copyable block. Translate the visible labels. When saving, use the exact role names below. Budget is a separate setting.

| Role | Job | Your choice |
| --- | --- | --- |
| Budget | Choose large, medium or small | |
| feature, refactoring | Build a feature or change how code is organized | |
| bug-fix | Find and fix a defect | |
| perf-issue | Improve performance | |
| hillclimb | Try changes against a measured goal | |
| judgment and prose | Weigh evidence and write | |
| arena runners | Propose competing solutions, at least two entries | |
| arena cross-judge pool | Score solutions, at least one explicit model | |
| swarm workers | Run local tasks, verify work and collect results | |
| interrogate reviewers | Challenge a change and reproduce problems, at least two entries | |

Keep the instructions next to the table short. Explain how to fill it in and which choices need different models.

- Enter `auto` to use the calling chat's model and effort where supported. Otherwise paste the full model ID followed by a space and a base effort. Put multiple entries in preference order, separated by commas. Only the three rows with minimum counts take lists.
- `large` keeps the chosen effort. `medium` lowers it one step and `small` lowers it two along `xhigh → high → medium → low`. Stop at `low`. Other supported levels can stay unchanged with `large`. They have no defined reduction. The budget leaves inherited choices alone.
- Each runner and reviewer entry starts one agent. For different perspectives, choose different models, preferably from different vendors. A multi-model review needs two distinct models. Changing the effort or the service that routes a model does not make it a different model.
- At most one judge runs. Put a model from a different vendor than the calling chat first. Include another vendor as a backup if the chat model may change. Neither parent alias can judge. Blind evaluations also need distinct candidates and a judge from a different model family than every candidate.

### 3. Show available models

{{catalog}} Check local workers against `codex debug models`. For Magpie routes, get the service URL from `magpie status --json` and read `id` and `reasoning_levels` from its `/v1/models` list. Keep only combinations supported by the caller and the selected service. For local workers, also require CLI support. If a required catalog is unavailable, identify the gap and stop before saving.

In the same reply, put **Available models** below the worksheet. Show one row per exact ID. Include the model vendor, service, supported base efforts and any limits on local workers. Mark unknown identities. Distinguish the model's maker from its routing service. Include `auto` as its own row and explain that `inherit-parent` means the same thing. Allow either only when the caller can use both parent settings. Local workers must support them in the CLI too.

Show which judges can serve the current chat when the vendor is known. Use full names throughout. Never encode choices as row numbers, letters or effort abbreviations. Do not preselect a model, service or budget.

### 4. Check the reply

Keep the draft in memory. Apply shared choices only to the jobs the user names. On edits, keep every other choice. Ask about all incomplete, ambiguous or unsupported cells together. Name the affected job, the problem and the valid options. Never substitute another service, round an effort or drop a seat.

Compute every **Run** value from **Base** and the budget, including list entries. Check both efforts against the exact model and caller. Keep aliases unchanged. Resolve them when checking model identity. Count repeats as seats but only once per model for diversity.

Report any limits before confirmation. The first verified judge from a different vendor than the parent runs in an ordinary arena. If none qualifies, the arena skips judging. A blind evaluation must wait for an eligible judge and distinct candidates. A multi-model review must wait for two distinct reviewers. Check eligibility again at dispatch because the parent may change.

### 5. Confirm and save

Show the selected budget, the resolved file path and all nine rows with **Base** and **Run** side by side. Ask once for confirmation of that table. After an edit, recheck and show the revised table for confirmation. On cancellation, silence or incomplete input, leave the file untouched.

{{save}}

Read the file back and compare the saved budget and rows to the confirmed choices. Report any mismatch. On success, link the file. Explain that the pstack skill that launches agents reads the file at its first role lookup in each new session and passes the selected settings to the agents. Use `$setup-pstack` to change the table.

Locate sibling skills relative to this skill or use their listed paths. Leave `AGENTS.md`, hooks and other settings untouched. Setup saves only the role table.

### 6. Optional follow-up

After saving, offer each missing capability once, separately from configuration. Check the project for an existing harness or skill first. Offer `$create-verification-skill` to exercise the real app and `$create-formal-verification-skill` to prove a property over a defined scope. Run either only if the user asks.
