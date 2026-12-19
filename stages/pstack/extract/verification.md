# Verify pstack extraction

List the agents and skills from the pinned distribution. Add only the release's Team Kit selections to the expected skills. Check the full destination inventory for omissions, extra entries and collisions.

Run [check-authority](../../../.agents/skills/check-authority/SKILL.md) with `--exact` for the agents tree and each selected skill directory against its own source. Compare any files at the skills root by Git object ID and mode. Record the source paths and the result of each comparison.
