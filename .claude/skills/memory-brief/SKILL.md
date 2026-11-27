---
description: Get a session briefing with relevant context, top entities, and any alerts. Use at the start of sessions to load context.
---

# Session Briefing

The briefing tool provides a quick overview of your memory state -- relevant recent context, top entities, and any pending alerts. Use it to orient yourself at the start of a session.

## When to Brief

- At the start of a new session
- When switching to a different project or topic
- When the user asks "what are we working on?" or "catch me up"

## How to Brief

```
engram_briefing({ context: "morning standup - what happened yesterday" })
```

Pass a context string to focus the briefing on relevant topics. Without context, you get a general overview.

## What You Get

- Recent relevant memories ranked by importance
- Top entities (people, projects, technologies) with memory counts
- Pending alerts (commitments, follow-ups, deadlines)
- Memory vault statistics
