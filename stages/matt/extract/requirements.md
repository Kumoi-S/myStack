# Extract Matt skills

Read the release's manifest and extra selections at the pinned commit. Resolve every published skill from the manifest. For each extra skill, prefer its published entry and use the release's fallback location only when unpublished.

Check that each selection resolves to one complete skill directory with a `SKILL.md`. Count the same published selection once. Stop on a missing directory, an ambiguous name or a destination collision.

Build a fresh tree with one directory per selected skill, named after the skill. Copy all files and Git modes. Replace the release's extraction destination only after the complete copy succeeds.
