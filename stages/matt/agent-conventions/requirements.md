# Normalize Matt work paths

In the release's copy of the selected skills, follow each artifact from creation to later use. Update defaults in instructions, templates, examples, routing advice and links together. Resolve `.agents/` from the target checkout root. Honor explicit destinations and existing tracker settings. Keep existing project documents available as references.

| Artifact | Default |
| --- | --- |
| Handoff and architecture report | Use the OS temporary directory. Name the report `architecture-review-<timestamp>.html`. |
| Standalone prototype | Use `.agents/prototype/`. If it needs the project's source layout, build or runtime, use a separate Git worktree and capture it on its branch. |
| One-off wizard and standalone diagnosis harness | Use `.agents/wizard/` and `.agents/diagnosing-bugs/` respectively. |
| Implementation exploration and research notes | Use `.agents/implement-spec/` when workers can read it. Keep research in `.agents/research/`. |
| New local Markdown tracker | Use `.agents/scratch/<feature>/`. Keep the tracker's internal layout, including the path from each feature to its tickets. |
| Setup documents | Use `.agents/{issue-tracker,domain,triage-labels}.md`. |
| Glossaries | Use `.agents/GLOSSARY.md` for one context. For several, use `.agents/GLOSSARY-MAP.md` and `.agents/contexts/<context>/GLOSSARY.md`. |
| Architecture decisions | Use `.agents/adr/` or `.agents/contexts/<context>/adr/`. |

Keep filenames and relative paths below each default unless specified above. Leave references to the project's own source files intact.
