---
name: timer
description: This skill should be used when the user asks to "set a timer", "/timer", "check in N seconds", "remind me later", or when scheduling a delayed check on a background process.
argument-hint: "<seconds> <message>"
---

# Timer

Parse args: first token = seconds, rest = message. Run Bash with `run_in_background: true`:

```
sleep <seconds> && echo "<message>"
```

When notification arrives, act on the message.
