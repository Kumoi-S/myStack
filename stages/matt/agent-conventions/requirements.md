# Normalize Matt skill work paths

Read the input tree and write the intermediate output, both as specified by the release. Paths in the tables are relative to the input tree; verify the calls against that tree. Resolve `.agents/` paths from the target checkout root. Update readers, templates, and pointers together. Read existing project docs as references and honor explicit output destinations.

| Workflow | Current path | New default |
| --- | --- | --- |
| Handoff (`handoff/SKILL.md`) | OS temp directory | `<os.tmpdir>/` |
| Architecture report (`improve-codebase-architecture/SKILL.md`) · report guide (`improve-codebase-architecture/HTML-REPORT.md`) | OS temp directory | `<os.tmpdir>/architecture-review-<timestamp>.html` |
| Prototype (`prototype/SKILL.md`) | Near the module or page being prototyped | `.agents/prototype/` for standalone prototypes. Use a separate Git worktree when the prototype needs the project's source layout, build, or runtime. Capture the prototype on its branch. |
| One-off wizard (`wizard/SKILL.md`) | Scratch directory or `scripts/` | `.agents/wizard/` |
| Standalone diagnosis harness (`diagnosing-bugs/SKILL.md`) | Scratch location | `.agents/diagnosing-bugs/` |
| Implementation exploration notes (`implement-spec/SKILL.md`) | Shared location | `.agents/implement-spec/` when workers can read it |
| Local Markdown tracker (`setup-matt-pocock-skills/issue-tracker-local.md`) · setup (`setup-matt-pocock-skills/SKILL.md`) | `.scratch/<feature>/` | `.agents/scratch/<feature>/` for new setups. Existing projects use their configured tracker path. |
| Skill setup docs (`setup-matt-pocock-skills/SKILL.md`) | `docs/agents/{issue-tracker,domain,triage-labels}.md` | `.agents/{issue-tracker,domain,triage-labels}.md` |
| Glossary and context map (`domain-modeling/GLOSSARY-FORMAT.md`) | Root `GLOSSARY.md` or `GLOSSARY-MAP.md` with `src/<context>/GLOSSARY.md` | `.agents/GLOSSARY.md` or `.agents/GLOSSARY-MAP.md` with `.agents/contexts/<context>/GLOSSARY.md` |
| ADRs (`domain-modeling/ADR-FORMAT.md`) | `docs/adr/` and `src/<context>/docs/adr/` | `.agents/adr/` and `.agents/contexts/<context>/adr/` |
| Research notes (`research/SKILL.md`) | Existing repo notes location or a path chosen by the agent | `.agents/research/` |

## Examples

| Source | Original | Replacement |
| --- | --- | --- |
| Local Markdown tracker (`setup-matt-pocock-skills/issue-tracker-local.md`) | One feature per directory: `.scratch/<feature-slug>/` | Use one directory per feature at `.agents/scratch/<feature-slug>/`. |
| Glossary (`domain-modeling/GLOSSARY-FORMAT.md`) | One `GLOSSARY.md` at the repo root. | One glossary at `.agents/GLOSSARY.md`. |
| Prototype (`prototype/SKILL.md`) | Locate the prototype code close to where it will actually be used (next to the module or page it's prototyping for) so context is obvious, but name it so a casual reader can see it's a prototype, not production. | Put standalone prototype code in `.agents/prototype/` and give it a name that identifies it as a prototype. Use a separate Git worktree when the prototype needs the project's source layout, build, or runtime. |
