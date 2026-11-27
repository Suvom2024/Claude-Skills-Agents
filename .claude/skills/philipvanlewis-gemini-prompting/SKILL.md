---
name: gemini-prompting
description: Internal guidance for composing Gemini prompts for coding, review, research, diagnosis, and image generation tasks
user-invocable: false
---

# Gemini Prompting Guidance

Internal guidance for composing Gemini prompts for coding, review, research, diagnosis, and image generation tasks.

## Trigger

When Claude Code needs to compose a prompt for any `/gemini:*` command or the `gemini-rescue` agent.

## Model Context

Gemini models differ from GPT models in important ways:

| Aspect | GPT (Codex) | Gemini |
|--------|-------------|--------|
| Context window | Large | 1M tokens -- can ingest entire codebases |
| Web access | None | Built-in Google Search grounding |
| Image generation | None | Nano Banana models (text-to-image) |
| MCP support | None | Native -- can use external tools |
| Code execution | Sandboxed | Sandboxed |
| Strengths | Code generation, refactoring | Research, analysis, multimodal |

## Prompt Recipes

### Code Review Prompt
```
Review the following code changes for bugs, security issues, and code quality problems.
Focus on: [specific areas if any]
Return your findings as JSON matching this schema: [schema]
```

### Adversarial Review Prompt
```
You are a red team security reviewer. Your job is to BREAK this code.
Find: injection vulnerabilities, auth bypasses, race conditions, data leaks, edge cases that crash.
For each finding, provide a concrete exploit scenario.
Focus area: [user's focus text]
```

### Research Prompt
```
Research the following question using web search. Cite your sources with URLs.
Question: [user's query]
Return a structured brief with summary, findings (with source URLs), and confidence level.
```

### Task Delegation Prompt
```
[Context about the repo and current state]
Task: [what to do]
Constraints: [any specific requirements]
Write the code and return the complete implementation.
```

### Image Generation Prompt
```
Generate [type]: [description]
Style: [clean/minimal/technical/professional]
Colors: [specific palette if any]
Format: [PNG/SVG/diagram]
```

## Anti-patterns

- Do NOT ask Gemini to "be creative" or "surprise me" -- be specific
- Do NOT include Claude-specific instructions (Gemini doesn't know Claude's tool system)
- Do NOT ask Gemini to use MCP tools unless you've confirmed they're configured in Gemini's settings
- Do NOT send more than 1M tokens of context -- truncate intelligently
- Do NOT ask Gemini for real-time data without explicitly requesting Google Search grounding
