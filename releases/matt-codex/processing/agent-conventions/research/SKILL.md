---
name: research
description: Investigate a question against high-trust primary sources and save the findings as Markdown in `.agents/research/` by default. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
disable-model-invocation: true
---

Spin up a **background agent** to do the research, so you keep working while it reads. Start it with a fresh context window.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Use existing project notes as references. Save the file in `.agents/research/` at the target checkout root unless the user specifies a destination. Report the path.
