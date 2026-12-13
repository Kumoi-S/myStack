---
status: reviewed
---

# pstack calls in Codex Desktop

∅ means delete the passage or field, including any words used only to set it.

## Tools

| Input | Codex |
| --- | --- |
| `Task` | `spawn_agent` |
| Copy its steps into the todolist tool first. | Copy its steps into a checklist in chat first. |
| Open a todolist | Open a checklist in chat |
| Add its steps to the todolist | Add its steps to the checklist in chat |
| the run's PR tool with `draft: false` | `mcp__codex_apps__github_create_pull_request` with `draft: false` on GitHub |
| AskQuestion | request_user_input_async |
| `allow_multiple: true` for category questions | ∅ |

In `automate-me` step 2, ask category questions in chat and allow multiple selections from 4–6 options.

## Subagents

| Input | Codex |
| --- | --- |
| Use `subagent_type: "poteto-agent"` for every `Task` you spawn directly in a playbook step. | Dispatch to the `poteto-agent` subagent for each task you delegate directly in a playbook step. |
| Respect the `subagent_type` set by `$interrogate`. | Keep the subagent type that `$interrogate` specifies. |
| For the same style, use `subagent_type: "poteto-agent"` and the resolved choice for its job. | Dispatch to the `poteto-agent` subagent for the same style. Use the resolved choice for its job. |
| Spawn `Task` with `subagent_type: "comment-sicko"` and the resolved `judgment and prose` choice. Pass the scope. | Dispatch to the `comment-sicko` subagent with the resolved `judgment and prose` choice. Pass the scope. |
| Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true` that explores and explains in one pass. | Dispatch to one read-only `generalPurpose` subagent to explore and explain in one pass. |
| Spawn one `generalPurpose` reviewer per entry in order, including repeats. | Dispatch to one `generalPurpose` subagent per reviewer entry in order, including repeats. |
| Use the resolved `judgment and prose` choice for one investigator per source. Keep agent mode because readonly strips MCP access. | Use the resolved `judgment and prose` choice for one investigator per source. |
| Use agent mode unless the step requires readonly access, which strips MCP. | Keep the subagent read-only when the step requires it. |
| `run_in_background: true` | ∅ |
| Resume an existing subagent | Send the follow-up to the original subagent |
| is_background: true | ∅ |

Use the default subagent for `generalPurpose`. Define `poteto-agent` and `comment-sicko` in `$CODEX_HOME/agents/<name>.toml`. Keep `name` and `description` and put each Markdown body in `developer_instructions`. Keep the parent-supplied absolute path to the active `poteto-mode/SKILL.md`.

## Models

| Input | Codex |
| --- | --- |
| List the model IDs and reasoning levels available to a `Task` subagent in this session. | List the model IDs and reasoning levels that `spawn_agent` supports in this session. |
| `(model, effort)` pair | `model` and `reasoning_effort` |

Map the pair only at subagent dispatch in `poteto-mode` and `interrogate`. For `auto` or `inherit-parent`, keep the agent type and omit both fields on every call, including retries.

Keep the pstack block in the global `$CODEX_HOME/AGENTS.md`. In `setup-pstack`, ask one question per turn in chat only. Preserve the optional import in step 2.

## Installation and help

| Input | Codex |
| --- | --- |
| Install with `/add-plugin pstack` in chat, or from Customize in the sidebar. | Install the bundled skills under `$CODEX_HOME/skills/` and `poteto-agent.toml` and `comment-sicko.toml` under `$CODEX_HOME/agents/`. If `CODEX_HOME` is unset, use `~/.codex`. |
| .cursor/skills/ | `.agents/skills/` |
| ~/.cursor/skills/ | `~/.agents/skills/` |
| In Claude Code, read `[the Claude Code adapter](../../docs/harness/claude-code.md)` once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code. | ∅ |
| The links here point into the installed plugin, which the user may not be able to open, so give the user the file's public copy: `https://github.com/cursor/plugins/blob/main/pstack/` followed by its path. | Link to the installed copy of a bundled file or the public URL of an upstream document. |
| `[Claude Code adapter](../../docs/harness/claude-code.md)` | `[Claude Code adapter](https://github.com/cursor/plugins/blob/main/pstack/docs/harness/claude-code.md)` |
| ../../docs/guide/ | `https://github.com/cursor/plugins/blob/main/pstack/docs/guide/` |
| ../../README.md | `https://github.com/cursor/plugins/blob/main/pstack/README.md` |
| Read `$poteto-mode`, do the work under it, and mention once that a Custom Mode keeps it on. | Read `$poteto-mode` and do the work under it. Remind the user once to start each new task with `$poteto-mode`. |
| spawn Cursor subagents, some with per-role models, and Custom Modes are a Cursor feature, so those parts may not work there. | spawn subagents, some with per-role models, so those parts may not work there. |
| Whether `$poteto-mode` stays on depends on how the user starts it: | ∅ |
| - Enter on `$poteto-mode` attaches the skill to one message. It fades as the chat moves on. | ∅ |
| - Option+Enter on Mac or Alt+Enter on Windows, or Use as Mode from the skill entry, makes it a Custom Mode. It stays in context every turn until the user exits the mode, and it stays out of casual turns. | ∅ |
| - Cursor's docs list Custom Modes in the Agents Window and the CLI. Elsewhere, start each new task with `$poteto-mode`. | Start each new task with `$poteto-mode`. |
| It was started with Enter. Start it as a Custom Mode, or start each task with `$poteto-mode`. | Start each task with `$poteto-mode`. |
| PR status → the **Babysit** playbook, not Cursor's built-in babysit skill. | PR status → the **Babysit** playbook. |
| Without `$poteto-mode`, a phrase such as "babysit this pr" can start Cursor's own skill for the same job instead. | ∅ |
| Cursor's Plan Mode | Codex Plan mode |
| `[Cursor's skills docs](https://cursor.com/docs/skills)` | `[Codex skills docs](https://developers.openai.com/codex/skills)` |

## Chat history

| Input | Codex |
| --- | --- |
| A local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path. Do not glob across `~/.cursor/projects/*/`, that crosses workspace boundaries and reads private chats from unrelated projects) | A thread in the active workspace returned by `list_threads` with `mode: "history"` |
| reads transcripts from the workspace-scoped path the parent provides | reads transcripts with `read_thread` using the filtered thread IDs the parent supplies for its slice |
| order candidates by real modification time (`ls -t`) | order candidates by thread update time, newest first |
| Transcripts live at `~/.cursor/projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl`, where `<slug>` is the workspace path with the leading slash dropped and each "/" turned into "-" (so `/Users/you/proj` becomes `Users-you-proj`). Every line is one chat message. | Read each in-scope transcript with `read_thread` using its `threadId`. |
| grep the topic first | search the scoped `read_thread` results for the topic first |
| Read this run's transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path). Don't glob across `~/.cursor/projects/*/`. That reads unrelated private chats. | Read the current thread with `read_thread`. |
| Read each candidate's local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names this path). Do not glob across `~/.cursor/projects/*/`. That crosses workspace boundaries and reads private chats from unrelated projects. | Read each candidate's thread with `read_thread`. |

For workspace history, use `list_threads` in history mode for active and archived threads separately. Filter by workspace before reading. In `automate-me` step 1, the parent looks up and filters the thread IDs before dispatching readers.

For `read_thread`, use `includeOutputs: true`, `cursor` for turns and `itemCursor` for items. For search or evidence checks, use `maxOutputCharsPerItem: 20000`. Truncated output is incomplete evidence.
