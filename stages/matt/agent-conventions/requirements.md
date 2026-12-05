# Normalize Matt skill work paths

Read the extraction output specified by the release and write `./output/`. The links below identify calls in the reference extraction `../extract/output/`; in a run, verify those calls against the actual input. Resolve `.agent/` paths from the target checkout root. Update readers, templates, and pointers together. Read existing project docs as references and honor explicit output destinations.

| Workflow | Current path | New default |
| --- | --- | --- |
| [Handoff](../extract/output/handoff/SKILL.md) | OS temp directory | `<os.tmpdir>/` |
| [Architecture report](../extract/output/improve-codebase-architecture/SKILL.md) · [report guide](../extract/output/improve-codebase-architecture/HTML-REPORT.md) | OS temp directory | `<os.tmpdir>/architecture-review-<timestamp>.html` |
| [Prototype](../extract/output/prototype/SKILL.md) | Near the module or page being prototyped | `.agent/prototype/` for standalone prototypes. Use a separate Git worktree when the prototype needs the project's source layout, build, or runtime. Capture the prototype on its branch. |
| [One-off wizard](../extract/output/wizard/SKILL.md) | Scratch directory or `scripts/` | `.agent/wizard/` |
| [Standalone diagnosis harness](../extract/output/diagnosing-bugs/SKILL.md) | Scratch location | `.agent/diagnosing-bugs/` |
| [Implementation exploration notes](../extract/output/implement-spec/SKILL.md) | Shared location | `.agent/implement-spec/` when workers can read it |
| [Local Markdown tracker](../extract/output/setup-matt-pocock-skills/issue-tracker-local.md) · [setup](../extract/output/setup-matt-pocock-skills/SKILL.md) | `.scratch/<feature>/` | `.agent/scratch/<feature>/` for new setups. Existing projects use their configured tracker path. |
| [Skill setup docs](../extract/output/setup-matt-pocock-skills/SKILL.md) | `docs/agents/{issue-tracker,domain,triage-labels}.md` | `.agent/{issue-tracker,domain,triage-labels}.md` |
| [Glossary and context map](../extract/output/domain-modeling/GLOSSARY-FORMAT.md) | Root `GLOSSARY.md` or `GLOSSARY-MAP.md` with `src/<context>/GLOSSARY.md` | `.agent/GLOSSARY.md` or `.agent/GLOSSARY-MAP.md` with `.agent/contexts/<context>/GLOSSARY.md` |
| [ADRs](../extract/output/domain-modeling/ADR-FORMAT.md) | `docs/adr/` and `src/<context>/docs/adr/` | `.agent/adr/` and `.agent/contexts/<context>/adr/` |
| [Research notes](../extract/output/research/SKILL.md) | Existing repo notes location or a path chosen by the agent | `.agent/research/` |

## Examples

| Source | Original | Replacement |
| --- | --- | --- |
| [Local Markdown tracker](../extract/output/setup-matt-pocock-skills/issue-tracker-local.md) | One feature per directory: `.scratch/<feature-slug>/` | Use one directory per feature at `.agent/scratch/<feature-slug>/`. |
| [Glossary](../extract/output/domain-modeling/GLOSSARY-FORMAT.md) | One `GLOSSARY.md` at the repo root. | One glossary at `.agent/GLOSSARY.md`. |
| [Prototype](../extract/output/prototype/SKILL.md) | Locate the prototype code close to where it will actually be used (next to the module or page it's prototyping for) so context is obvious, but name it so a casual reader can see it's a prototype, not production. | Put standalone prototype code in `.agent/prototype/` and give it a name that identifies it as a prototype. Use a separate Git worktree when the prototype needs the project's source layout, build, or runtime. |

## Check

Verify changed readers, writers and pointers against the actual input and keep unrelated files unchanged. If an output is missing or a changed reference cannot be verified, stop.
