---
description: Delegate an investigation, fix, or analysis task to the gemini-rescue subagent
argument-hint: '<prompt describing what to investigate or build>'
disable-model-invocation: true
allowed-tools: Task
---

# /gemini:rescue

Delegate investigation, implementation, or analysis to the Gemini rescue subagent. Use when Claude Code is stuck, wants a second opinion, or needs to hand off a substantial task.

## When to use

- Claude Code is stuck on a problem and wants a fresh perspective
- A task would benefit from Gemini's 1M token context window
- Web research is needed to solve the problem (Gemini has Google Search built in)
- You want an independent second implementation or diagnosis pass

## Behavior

Invoke the `gemini-rescue` agent with the user's prompt. The agent forwards the task to Gemini CLI via the companion script's `task` subcommand.

**Syntax:**

```
/gemini:rescue [prompt describing what to investigate or build]
```

**Examples:**

```
/gemini:rescue investigate why the auth flow fails on Windows 11 with Secure Boot enabled
/gemini:rescue review the entire src/ directory for security vulnerabilities
/gemini:rescue research best practices for BLE GATT audio streaming on Windows
```

The rescue agent is a **thin forwarder** -- it passes the prompt to Gemini and returns the output unchanged. It does NOT independently read files, modify code, or add its own analysis.
