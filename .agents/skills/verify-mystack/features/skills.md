# Explicit calls and first setup

Users choose which skill runs. On first pstack setup they also choose a budget and the model for every role.

## Sub-features

- `flags` checks each skill's two invocation settings.
- `calls` checks what the user and a delegate can invoke.
- `roles` checks confirmation, cancellation and reuse.

## How to get to it (user POV)

Open the selected skill's `SKILL.md` and `agents/openai.yaml`. In an isolated Codex profile, try a plain request and an explicit skill name. Start configuration with `$setup-pstack`.

## Driving it with Git and Codex

Preconditions: Run the [release drive](trees.md) for the selected suite. For live checks use a disposable profile with only the authorized candidate. Keep the Matt and pstack profiles separate.

- **Metadata.** Run `Select-String -Path "$proof/*.txt" -Pattern 'Both invocation flags'`. From the explicit invocation stage onward, require `disable-model-invocation: true` in each header and `policy.allow_implicit_invocation: false` in each YAML file. Review call names and retained fields separately.
- **Discovery.** In separate fresh sessions try a plain request, then `$poteto-help` for pstack or `$ask-matt` for Matt. Record actual skill loads. Give a delegate the absolute path to `worker.md` on the first line of its kickoff. Check that it can locate and read `$poteto-mode` by name.
- **Setup.** In the isolated profile try `$setup-pstack` with no saved file and with a legacy table. Expect nine blank roles. Give only a budget, then cancel. Compare the file or its absence before and after. Confirm a full user-selected table, repeat the same budget and compare the saved efforts and list order. Test an unavailable role and require dispatch to stop.

## Gotchas

Reading setup instructions gives no runtime evidence. Do not run an intermediate Cursor setup against a real home directory. If there is no authorized runnable candidate or no confirmed model table, mark the affected live paths blocked.
