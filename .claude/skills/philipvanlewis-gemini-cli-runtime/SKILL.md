---
name: gemini-cli-runtime
description: Internal helper contract for calling the gemini-companion runtime from Claude Code
user-invocable: false
---

# Gemini CLI Runtime

Internal helper contract for calling the Gemini companion runtime from Claude Code.

## Trigger

When any command or agent needs to invoke the Gemini CLI through the companion script.

## Invocation

All Gemini operations go through the companion script:

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/gemini-companion.mjs" <subcommand> [options]
```

### Subcommands

| Subcommand | Description |
|-----------|-------------|
| `setup` | Check CLI availability, auth status, extensions |
| `review` | Code review of git changes |
| `adversarial-review` | Adversarial/red-team code review |
| `task` | Execute a freeform task |
| `research` | Web-grounded research query |
| `image` | Generate or edit images |
| `status` | Show job status |
| `result` | Retrieve completed job output |
| `cancel` | Cancel a running job |

### Common flags

| Flag | Effect |
|------|--------|
| `--wait` | Block until complete (default for most commands) |
| `--background` | Return immediately, track as background job |
| `--json` | Return structured JSON output |
| `--model <id>` | Override the default Gemini model |

### Execution modes

**Foreground (--wait):**
Use `Bash(command, { timeout: 300000 })` -- Gemini tasks can take up to 5 minutes.

**Background (--background):**
Use `Bash(command, { run_in_background: true })` -- returns job ID immediately.
Follow up with `status` or `result` subcommands.

### Environment

The companion script respects these environment variables:

| Variable | Purpose |
|----------|---------|
| `GEMINI_API_KEY` | API key auth (overrides OAuth) |
| `GOOGLE_CLOUD_PROJECT` | Vertex AI / Code Assist project |
| `NANOBANANA_MODEL` | Default image generation model |

### Safety rules

1. Do NOT run `gemini` CLI directly -- always go through the companion script
2. The companion script handles job tracking, error formatting, and output parsing
3. Timeouts: review/task = 5 min, research = 2 min, image = 1 min
4. If a command times out, check `/gemini:status` -- it may still be running in background
