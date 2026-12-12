# Let the user choose each role's model

## Setup

In `skills/setup-pstack/SKILL.md`, keep the nine role labels. Replace the preset table and automatic upgrades with a blank first setup.

1. List the models and reasoning levels available to each role. Check local worker options against `codex debug models`.
2. Ask the user for a budget and a model for each role. Show the job each role does. Collect ordered lists for runners, cross-judges and reviewers. Start every role empty, even if a legacy file contains values. A user can explicitly assign the same choice to several roles.
3. Keep the three budget levels and their effort adjustments. Show the resulting model and effort for each role or list entry. Allow `auto` and `inherit-parent` only by explicit choice where the role permits inheritance.
4. Ask for any missing or unsupported choice. Save the whole table only after the user confirms it. Distinguish this file from legacy defaults. On later runs, show the saved choices and change only what the user requests. Keep the previous file on cancellation.

Keep the optional verification skills and the skill lookup instruction.

## Dispatch

Remove the fixed `model` field from `agents/poteto-agent.md`. It sets a model for the agent itself. Each caller must now supply the user's choice for the job.

Use the confirmed role table in `poteto-mode`, its playbooks and the skills that delegate work. Update `poteto-help` to match. With no confirmed table, a missing role or an unavailable choice, stop before dispatch and direct the user to `$setup-pstack`. Only an explicit inheritance choice uses the parent model.

Keep the worker's named race override and local launch rules. Require at least two runners and two reviewers. Count distinct models after resolving aliases. If a multi-model review or blind evaluation lacks the required models or judge, ask the user to revise the list.

Remove model names from examples, exceptions and fallbacks. Keep the current tool and path names for the naming stage.
