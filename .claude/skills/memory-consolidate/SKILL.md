---
description: Run memory consolidation to distill episodic memories into semantic knowledge. Use at the end of long sessions or when memory quality needs maintenance.
---

# Memory Consolidation

Consolidation distills raw episodic memories (individual conversations, events) into higher-level semantic knowledge (patterns, insights, generalized facts). This keeps your memory lean and high-signal over time.

## When to Consolidate

- At the end of a long or productive session
- When the user asks you to "organize your memories" or "consolidate"
- Periodically (every few hours of active use)
- You do NOT need to consolidate after every interaction

## How It Works

```
engram_consolidate()
```

The consolidation engine:
1. Finds clusters of related episodic memories
2. Extracts patterns and generalized knowledge
3. Creates semantic memories that summarize the patterns
4. Detects and resolves contradictions between memories
5. Discovers entity relationships

## Best Practices

- Consolidation is automatic in most setups (fires on session end via hooks)
- Manual consolidation is useful after intensive work sessions
- Report what was consolidated: "I consolidated 12 episodes into 3 insights about the API redesign"
- Do not consolidate too frequently -- let episodes accumulate for better pattern detection
