# Explicit calls and first setup

Users choose which skill runs and review pstack's model settings.

## Sub-features

- `flags` checks each skill's two invocation settings.
- `calls` checks what the user and a delegate can invoke.
- `roles` checks confirmation, cancellation and reuse.

## How to get to it (user POV)

Open the selected skill's `SKILL.md` and `agents/openai.yaml`. In an isolated Codex profile, try a plain request and an explicit skill name. Start configuration with `$setup-pstack`.

## Driving it with Git and Codex

Preconditions: Run the [release drive](trees.md) for the selected suite. For live checks use a disposable profile with only the authorized candidate. Keep the Matt and pstack profiles separate.

- **Metadata.** Run `Select-String -Path "$proof/*.txt" -Pattern 'Both invocation flags'`. Compare the flags, call names and retained fields with `stages/<suite>/codex-skill-invocation/verification.md` at the selected revision.
- **Discovery.** In separate fresh sessions try a plain request, then `$poteto-help` for pstack or `$ask-matt` for Matt. Record actual skill loads. For pstack, use the same invocation criteria to check delegate lookup.
- **Setup.** When testing `$setup-pstack`, follow the setup checks in `stages/pstack/role-models/verification.md` at the selected revision. Use an isolated profile. Record the conversation and compare files before and after each case.

## Gotchas

Reading setup instructions gives no runtime evidence. Do not run an intermediate Cursor setup against a real home directory. If there is no authorized runnable candidate, mark the affected live paths blocked.
