---
status: ready-for-human
---

# pstack calls in Codex Desktop

## Tools

| Input | Codex |
| --- | --- |
| `Task` | `spawn_agent` |
| Copy its steps into the todolist tool first. | Copy its steps into a checklist in chat first. |
| Open a todolist | Open a checklist in chat |
| Add its steps to the todolist | Add its steps to the checklist in chat |
| the run's PR tool with `draft: false` | `mcp__codex_apps__github_create_pull_request` with `draft: false` on GitHub |
| `AskQuestion` | `request_user_input_async` |

In Codex Desktop, ask in chat if `request_user_input_async` is unavailable or the `automate-me` survey lets the user select multiple categories from 4–6 options.

## Subagents

| Input | Codex |
| --- | --- |
| Use `subagent_type: "poteto-agent"` for any `Task` subagent you spawn directly inside a playbook step. | Dispatch to the `poteto-agent` subagent for each subagent you spawn directly inside a playbook step. |
| spawn it with `subagent_type: "poteto-agent"` | Dispatch to the `poteto-agent` subagent. |
| Spawn `Task` with `subagent_type: "comment-sicko"`. Pass the scope. | Dispatch to the `comment-sicko` subagent with the scope. |
| Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true` that explores and explains in one pass. | Dispatch to one read-only `generalPurpose` subagent to explore and explain in one pass. |
| Spawn each adversary as `generalPurpose`. | Dispatch to a `generalPurpose` subagent for each adversary. |
| Spawn one investigator subagent per source, in agent mode because readonly strips MCP access, and ask each | Spawn one investigator subagent per source and ask each |
| agent mode (readonly strips MCP), file pointers not inlined context, and an explicit model per role | file pointers not inlined context, and an explicit model per role |
| `run_in_background: true` | Omit `run_in_background`. |
| Resume an existing subagent | Send the follow-up to the original subagent |
| is_background: true | Omit `is_background`. |
| model: claude-opus-5-5-xhigh-fast | Take the `poteto-agent` model from the calling role. |

Use the default subagent for `generalPurpose`. Define `poteto-agent` and `comment-sicko` in `$CODEX_HOME/agents/<name>.toml`. Keep `name` and `description` and put each Markdown body in `developer_instructions`.

## Models

| Input | Codex |
| --- | --- |
| `~/.cursor/rules/pstack-models.mdc` | `$CODEX_HOME/pstack-models.md` |
| `alwaysApply: true` | Omit the Cursor rule frontmatter. |
| Enumerate the model slugs you can pass to a `Task` subagent | Check `codex debug models` against the `spawn_agent` model choices. |
| `auto` or `inherit-parent` | Leave `model` and `reasoning_effort` unset. |
| The effort token is the last token, or the one before a trailing `fast`. | The effort is the last token of each explicit `<model> <effort>` pair. |
| `claude-opus-5-5-xhigh-fast` | `model: linkapi/claude-opus-5-5` with `reasoning_effort: xhigh` |
| `claude-opus-5-5-high-fast` | `model: linkapi/claude-opus-5-5` with `reasoning_effort: high` |
| `claude-opus-5-5-medium-fast` | `model: linkapi/claude-opus-5-5` with `reasoning_effort: medium` |
| `claude-opus-5-5-low-fast` | `model: linkapi/claude-opus-5-5` with `reasoning_effort: low` |

Use only supported model and effort pairs. Drop the Cursor `-fast` suffix. For other role slugs, match `model` by family and version and use the budget-adjusted effort as `reasoning_effort`. Match panel families and vendors by model identity. In `setup-pstack`, ask the user to choose for unavailable seats, including Fable 5.2 and Gemini 4 Neon in this catalog.

Read `$CODEX_HOME/pstack-models.md` at the first role lookup each session. `$CODEX_HOME` defaults to `~/.codex`.

## Installation and help

| Input | Codex |
| --- | --- |
| Install with `/add-plugin pstack` in chat, or from Customize in the sidebar. | Install the bundled skills under `~/.codex/skills/`. |
| .cursor/skills/ | `.agents/skills/` |
| ~/.cursor/skills/ | `~/.agents/skills/` |
| In Claude Code, read | Omit the Claude Code adapter preface. |
| ../../docs/harness/claude-code.md | `https://github.com/cursor/plugins/blob/main/pstack/docs/harness/claude-code.md` in the Claude Code introduction |
| ../../docs/guide/ | `https://github.com/cursor/plugins/blob/main/pstack/docs/guide/` |
| ../../README.md | `https://github.com/cursor/plugins/blob/main/pstack/README.md` |
| - Option+Enter on Mac or Alt+Enter on Windows, or Use as Mode from the skill entry, makes it a Custom Mode. It stays in context every turn until the user exits the mode, and it stays out of casual turns. | Start each new task with `$poteto-mode`. |
| Cursor's Plan Mode | Codex Plan mode |
| https://cursor.com/docs/skills | `https://developers.openai.com/codex/skills` |
| Frontmatter `disable-model-invocation: true` by default. | Set `policy.allow_implicit_invocation: false` by default in the generated skill's `agents/openai.yaml`. |

In `poteto-help/SKILL.md` lines 13 and 145, replace the Custom Mode advice with the same per-task call.

For `automate-me`, add a separate instruction to the applicable `AGENTS.md` to use the generated skill on every turn only if the user explicitly requests it.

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

For workspace history, page through `list_threads` for active and archived threads separately. Filter by workspace before reading. For each `read_thread` call, set `includeOutputs: true` and follow all turn and item pages.

For the audit, include Desktop, CLI, archived and subagent threads. Match the thread directory or tool path to the worktree or a descendant. Feed the newest match to `LAST_CHAT` and the existing four-day check. Incomplete coverage leaves recency unknown and any `safe` verdict unconfirmed. Keep the existing buckets.
