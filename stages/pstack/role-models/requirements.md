# Set pstack models by role

Adapt the release's working copy of the accepted local worker tree. Keep the author's role names, budget rules and per-role overrides. Use the [role defaults](../setup-worksheet/requirements.md#role-defaults) throughout pstack.

## Setup

Apply the [setup changes](../setup-worksheet/requirements.md) to the model setup skill before adapting callers. Only setup can edit the pstack block in the user's `$CODEX_HOME/AGENTS.md`, and only after the user confirms it.

## Dispatch

1. Remove the delegate's fixed `model` setting. Keep the parent's path to the active `poteto-mode/SKILL.md`. Preserve the upstream division of work between the parent and delegates.
2. Trace every dispatch, retry and example. Take each role from the pstack block in the global instructions. Use the corresponding setup default for an absent block or missing line. Treat a saved effort as already budgeted. Keep the author's job adjustments for non-panel roles and the `xhigh` ceiling. Keep each panel seat's own effort. Use the same two service spellings as setup.
3. Split an explicit choice at the last hyphen. Pass the ID and effort separately. For `auto` or `inherit-parent`, omit both arguments on subagent calls, including retries. Do not probe inheritance or change the agent type. For a separate CLI worker, keep the local launch rules and named race overrides. Resolve inherited settings for that process before launch.
4. Keep at least two runners and two reviewers. Count each alias as a seat. Resolve identity only for diversity or independence checks. Preserve the input's rules for when judging is required. Keep deterministic decisions independent of judge availability when the workflow permits them. When judging is required, use the first eligible judge from another vendor. Preserve blinding, candidate separation and multi-model review. Keep the author's same-family fallback within the effort limit. Report any fallback. If no valid choice remains, ask the user.
5. Align `poteto-help` and any examples with setup. Keep project verification offers out of the setup walkthrough. Keep `$create-verification-skill` and `$create-formal-verification-skill` available as separate commands. Remove rules specific to retired upstream models. Do not restore the separate model file, confirmation marker or inheritance probes during naming. Leave tool names for the naming stage.

Preserve unrelated files and Git modes. Hand the tree and the setup check to the independent verifier.
