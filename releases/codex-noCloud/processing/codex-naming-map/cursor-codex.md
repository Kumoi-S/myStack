---
status: ready-for-human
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

In Codex Desktop, use chat when `request_user_input_async` is unavailable and for the `automate-me` category survey, which lets the user select multiple answers from 4–6 options.

## Subagents

| Input | Codex |
| --- | --- |
| Use `subagent_type: "poteto-agent"` for every `Task` you spawn directly in a playbook step. | Dispatch to the `poteto-agent` subagent for each task you delegate directly in a playbook step. |
| Respect the `subagent_type` set by `$interrogate`. | Keep the subagent type that `$interrogate` specifies. |
| For the same style, use `subagent_type: "poteto-agent"` and the confirmed choice for its job. | Dispatch to the `poteto-agent` subagent for the same style. Use the confirmed choice for its job. |
| Spawn `Task` with `subagent_type: "comment-sicko"` and the confirmed `judgment and prose` choice. Pass the scope. | Dispatch to the `comment-sicko` subagent with the confirmed `judgment and prose` choice. Pass the scope. |
| Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true` that explores and explains in one pass. | Dispatch to one read-only `generalPurpose` subagent to explore and explain in one pass. |
| Spawn one `generalPurpose` reviewer per entry in order, including repeats. | Dispatch to one `generalPurpose` subagent per reviewer entry in order, including repeats. |
| Use the confirmed `judgment and prose` choice for one investigator per source. Keep agent mode because readonly strips MCP access. | Use the confirmed `judgment and prose` choice for one investigator per source. |
| Use agent mode unless the step requires readonly access, which strips MCP. | Keep the subagent read-only when the step requires it. |
| `run_in_background: true` | ∅ |
| Resume an existing subagent | Send the follow-up to the original subagent |
| is_background: true | ∅ |

Use the default subagent for `generalPurpose`. Define `poteto-agent` and `comment-sicko` in `$CODEX_HOME/agents/<name>.toml`. Keep `name` and `description` and put each Markdown body in `developer_instructions`.

## Models

| Input | Codex |
| --- | --- |
| `~/.cursor/rules/pstack-models.mdc` | `$CODEX_HOME/pstack-models.md` |
| `alwaysApply: true` in the frontmatter, then | ∅ |
| List the model IDs and supported reasoning levels available to `Task` in this session. | List the model IDs and reasoning levels that `spawn_agent` supports in this session. |
| `(model, effort)` pair | `model` and `reasoning_effort` |

Map the pair only at dispatch in `poteto-mode` and `interrogate`. In Codex Desktop, pass each confirmed `Run` pair unchanged to `spawn_agent`. For an explicit `auto` or `inherit-parent`, omit `model` and `reasoning_effort` only if the subagent will inherit both from the parent. Otherwise, pass the parent's actual pair. Stop if you cannot verify or use that pair. For CLI workers, resolve both settings before launch and pass `--model <model>` and `-c 'model_reasoning_effort="<effort>"'`.

Read `$CODEX_HOME/pstack-models.md` at the first role lookup each session. `$CODEX_HOME` defaults to `~/.codex`.

## Installation and help

| Input | Codex |
| --- | --- |
| Install with `/add-plugin pstack` in chat, or from Customize in the sidebar. | Install the bundled skills under `~/.codex/skills/` and `poteto-agent.toml` and `comment-sicko.toml` under `$CODEX_HOME/agents/`. |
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
| the active workspace's `agent-transcripts/` directory | `list_threads` with `mode: "history"` |
| the workspace-scoped path the parent provides | the filtered thread IDs the parent passes to each reader for its slice |
| order candidates by real modification time (`ls -t`) | order candidates by thread update time, newest first |
| `~/.cursor/projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl` | `read_thread` with the matching `threadId` |
| grep the topic first | search the scoped `read_thread` results for the topic first |
| Read this run's transcript | Read the current thread with `read_thread`. |
| Read each candidate's local transcript | Read each candidate's thread with `read_thread`. |
| transcripts="$HOME/.cursor/projects/$slug/agent-transcripts" | Use `list_threads` and `read_thread` for worktree activity in `worktree-audit.sh`. |

For workspace history, page through `list_threads` for active and archived threads separately. Filter by workspace before reading. For each `read_thread` call, set `includeOutputs: true` and follow all turn and item pages. When searching or checking evidence, also set `maxOutputCharsPerItem: 20000`. Treat any item that remains truncated as incomplete evidence.

In `automate-me`, `session-pickup`, `eval` and `show-me-your-work`, the workspace filter replaces the system prompt's transcript path and the restriction on globbing `~/.cursor/projects/*/`. In `recall`, the thread lookup replaces the workspace slug and JSONL layout.

For the audit, include Desktop, CLI, archived and subagent threads. Match the thread directory or tool path to the worktree or a descendant. Feed the newest match to `LAST_CHAT` and the existing four-day check. Incomplete coverage leaves recency unknown and any `safe` verdict unconfirmed. Keep the existing buckets.
