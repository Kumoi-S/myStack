# Schedule follow-ups in Codex

In the release's working copy, identify every instruction that schedules a later turn, including help, recipes and delegated work. Distinguish these from in-turn waits, ordinary loops and tools that check status.

1. Define the shared scheduling rule once in the parent instructions. Schedule a `heartbeat` in the current thread. Give its prompt a checkable stop condition, resume with current state and delete the heartbeat when the condition holds.
2. Preserve each caller's interval, scope, progress checks and stopping rule. For event-driven wake-ups such as CI completion, use a long polling interval. When no interval is specified, schedule the next useful check. Keep the underlying status check and worker reasoning instructions intact.
3. Align examples and troubleshooting with scheduled turns. Remove claims that require a host-specific scheduler. Leave unrelated host features and in-turn waits alone.
4. Omit the webhook-only skill excluded by the release and its references. If another required workflow depends on an event that cannot be polled, report the gap and stop.
