# Extract pstack agents and skills

From the pinned distribution named by the release, copy the entire `agents/` and `skills/` directories. Add each Team Kit skill selected by the release under `skills/` with its original directory name.

Check that both roots and every selected skill directory exist. Require a `SKILL.md` for each selected skill. Stop on a missing input or a name collision. Build a fresh tree with all files and Git modes. Replace the release's extraction destination only after the complete copy succeeds.
