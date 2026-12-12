---
name: setup-pstack
description: Choose a reasoning budget and the model for each pstack role. Use for $setup-pstack, "configure pstack models", "pstack budget", or changing saved choices.
disable-model-invocation: true
---

# Setup pstack

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.

## Steps

### 1. Check for confirmed choices

Read `~/.cursor/rules/pstack-models.mdc` if it exists. Only `# roles-confirmed: 1` identifies a table the user confirmed here.

On first setup, start with no budget and all nine roles empty, including the lists. Ignore every value in a legacy file. On later runs, show the saved budget and table. Keep the choices and list order unless the user asks for a change. Flag missing or invalid entries for the user to resolve. Work in memory until confirmation.

### 2. Show the choices for each job

List the model IDs and supported reasoning levels available to `Task` in this session. Check local workers against `codex debug models`. For `swarm workers`, offer only pairs that both callers support. If you cannot verify availability, explain what is missing and stop without writing.

| Role | Job | Selection |
|---|---|---|
| `feature, refactoring` | Implement features and refactor code | One |
| `bug-fix` | Investigate and fix defects | One |
| `perf-issue` | Fix performance problems | One |
| `hillclimb` | Try changes against a measured target | One |
| `judgment and prose` | Analyze evidence, make recommendations and write | One |
| `arena runners` | Produce competing solutions | Ordered list |
| `arena cross-judge pool` | Score solutions independently of the parent | Ordered list |
| `swarm workers` | Run local jobs, verify work, search chat history, handle routine edits and dispatch evals | One |
| `interrogate reviewers` | Try to break a change and prove each finding | Ordered list |

### 3. Ask for the budget and each selection

Use `AskQuestion` for the initial budget or a requested budget change. Offer `large — xhigh reasoning`, `medium — high reasoning` and `small — medium reasoning`. These labels show the result for a base effort of `xhigh`. A budget never selects a model.

Show each job with its available pairs. On first setup, ask for a model and base effort for every entry. On repeat runs, ask only about requested changes and choices that need repair. Share a choice across roles only when the user names those roles. Ask for each list in order of preference. Keep repeats. Each runner or reviewer entry gets one seat, including aliases. Require at least two runner entries and at least two reviewer entries. The judge pool needs at least one entry. Only the first judge known to be from a different vendor than the parent runs.

Offer `auto` and `inherit-parent` only where the caller can use the parent's model and effort. Both require an explicit choice. Neither can judge. Keep aliases unchanged when the budget changes.

### 4. Calculate and validate effort

Start from the user's base effort for each explicit model, including every list entry. Follow `xhigh → high → medium → low`. Keep the base for `large`, move down one step for `medium` and two for `small`. Stop at `low`. Always calculate from the base, never from a previous result.

Check both the base and resulting `(model, effort)` pairs against the options for that role. Ask again for any missing, ambiguous or unsupported choice, including an empty list. Never substitute a model or round to another available effort.

### 5. Confirm and save

Show the budget and all nine rows with the base and resulting choices side by side. Show inherited entries as the chosen alias and explain which parent settings they use. After any change, validate and show the revised table again. Ask the user to confirm the whole table. On cancellation, an incomplete answer or no confirmation, leave the file untouched.

Only after confirmation, replace the whole rule at `~/.cursor/rules/pstack-models.mdc`. Use `alwaysApply: true` in the frontmatter, then `# roles-confirmed: 1` and `# budget: <large|medium|small>` with the selected budget. Write a table with columns `Role`, `Base` and `Run`. Use each label above once. In both choice columns write a `(model, effort)` pair or the explicit alias. For lists, use ordered entries in square brackets and keep the same positions in both columns. Callers use `Run`.

### 6. Confirm

Tell the user the rule applies to new sessions and `$setup-pstack` can update it.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with $create-verification-skill." On yes, invoke `$create-verification-skill`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with $create-formal-verification-skill." On yes, invoke `$create-formal-verification-skill`. On no, move on without pushing.

### 9. Tell Codex where to find skills

Append the line `Find skills in ~/.codex/skills/$skill-name` to `~/.codex/AGENTS.md`.
