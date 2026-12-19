# Call pstack skills by name

Inventory the skills in the release's working copy. Apply the [explicit invocation standard](../../shared/explicit-invocation.md) to every skill and its callers. Trace aliases and calls through descriptions, instructions, examples and supporting files. Preserve how each caller selects its target.

- Include calls from agents, playbooks and recipes, including shorthand for principle skills. In help, require explicit setup and list all Team Kit skills selected by the release.
- Remove sibling-directory lookup rules and slash-only invocation claims. Pass the absolute path to the active `poteto-mode/SKILL.md` to each delegate. Keep the kickoff's path to `worker.md`.
- Have delegates read that copy of `$poteto-mode` in full before working. If the path is missing or unreadable, ask the parent. Remove Cursor plugin searches and keep setup free of global skill search paths.
