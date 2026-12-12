# Issue tracker: Local Markdown

Resolve `.agents/` from the target checkout root. Store issues and specs as Markdown files. The paths below use `.agents/scratch/` for a new setup. Use the configured path throughout for an existing tracker. Honor explicit destinations.

## Conventions

- Use one directory per feature at `.agents/scratch/<feature-slug>/`.
- The spec is `.agents/scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.agents/scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- Triage state is recorded as a `Status:` line near the top of each issue file (see `.agents/triage-labels.md` for the role strings if `triage` is installed)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading

## When a skill says "publish to the issue tracker"

Create the spec or ticket under `.agents/scratch/<feature-slug>/` or the project's configured feature directory. Create the directory if needed.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Wayfinding operations

Used by `$wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.agents/scratch/<effort>/map.md` (the Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.agents/scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in the body. A `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:` line records `claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file it lists is `resolved`.
- **Frontier**: scan `.agents/scratch/<effort>/issues/` for files that are open, unblocked, and unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then append a context pointer (gist + link) to the map's Decisions-so-far in `map.md`.
