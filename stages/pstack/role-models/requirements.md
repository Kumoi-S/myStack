# Set pstack models by role

Start from the tree with local workers. Keep the author's role names, budget rules and per-role overrides. Use the nine [role defaults](../setup-worksheet/requirements.md#role-defaults) throughout pstack.

## Setup

Apply the [setup changes](../setup-worksheet/requirements.md) to the upstream `skills/setup-pstack/` before adapting callers. Only setup can edit the pstack block in the user's `$CODEX_HOME/AGENTS.md`, and only after the user confirms it.

## Dispatch

1. Remove the fixed `model` from `agents/poteto-agent.md`. Keep the parent's path to the active `poteto-mode/SKILL.md`. Preserve the upstream division of work between the parent and delegates.
2. In `poteto-mode`, its playbooks, `arena`, `interrogate`, `swarm` and other callers, take each role from the pstack block in the global instructions. Use the role default from the setup skill's default table (currently in step 5) for an absent block or missing line. Treat a saved effort as already budgeted. Keep the author's job adjustments for non-panel roles and the `xhigh` ceiling. Keep each panel seat's own effort. Use the same two service spellings as setup. Locate the default table by its purpose, with the current step number as a cross-check.
3. Split an explicit choice at the last hyphen. Pass the ID and effort separately. For `auto` or `inherit-parent`, omit both arguments on subagent calls, including retries. Do not probe inheritance or change the agent type. For a separate CLI worker, keep the local launch rules and named race overrides. Resolve inherited settings for that process before launch.
4. Keep at least two runners and two reviewers. Count each alias as a seat. Resolve identity only for diversity or independence checks. When an evaluation requires a judge, use the first eligible judge from another vendor. Preserve the upstream condition that deterministic checks can decide an evaluation without a judge. Keep the blind evaluation and multi-model review requirements when those workflows run. Keep the author's same-family fallback within the effort limit. Report any fallback. If no valid choice remains when a judge is required, ask the user.
5. Align `poteto-help` and any examples with setup. Remove the two verification offers from the setup walkthrough. Keep `$create-verification-skill` and `$create-formal-verification-skill` available as separate commands. Remove rules specific to retired upstream models. Do not restore the separate model file, confirmation marker or inheritance probes during naming. Leave tool names for the naming stage.

Preserve unrelated files and Git modes. Hand the tree and the setup check to the independent verifier.
