# MCP Servers, LSP Config, and Keybindings

## MCP Servers Config (`.mcp.json`)

MCP servers are configured via `.mcp.json` (or `mcp.json`) at the project root or in user config dirs.

```json
{
  "mcpServers": {
    "server-name": {
      "type": "stdio",
      "command": "command-name",
      "args": ["--arg1"],
      "env": {"KEY": "value"},
      "cwd": "/path/to/cwd",
      "enabled": true,
      "timeout": 30000,
      "auth": {
        "type": "oauth",
        "credentialId": "my-cred"
      }
    },
    "http-server": {
      "type": "http",
      "url": "https://example.com/mcp",
      "headers": {"Authorization": "Bearer token"}
    }
  },
  "disabledServers": ["server-name"]
}
```

**Fields:**
- `type`: `"stdio"` (default), `"http"`, or `"sse"`
- `command`: Executable path (required for stdio)
- `args`: Array of command arguments
- `env`: Environment variables map
- `cwd`: Working directory for the server process
- `enabled`: Boolean, defaults to `true`
- `timeout`: Connection timeout in milliseconds, defaults to `30000`
- `auth`: Authentication config with `type` (`"oauth"` or `"apikey"`) and optional credential fields
- `oauth`: OAuth-specific client credentials

## LSP Config (`lsp.json` / `.lsp.json` / `lsp.yml`)

LSP servers are configured via `lsp.json`, `.lsp.json`, `lsp.yml`, or `.lsp.yml` in the project root, config dirs, or user home.

```json
{
  "servers": {
    "typescript-language-server": {
      "command": "typescript-language-server",
      "args": ["--stdio"],
      "fileTypes": [".ts", ".tsx", ".js", ".jsx"],
      "rootMarkers": ["package.json", "tsconfig.json"]
    }
  },
  "idleTimeoutMs": 300000
}
```

**Fields per server:**
- `command`: Executable name or path
- `args`: Array of arguments
- `fileTypes`: Array of file extensions this server handles
- `rootMarkers`: Files/directories that indicate a project root for this server
- `disabled`: Boolean to disable this server

**Priority (highest to lowest):**
1. Project root files
2. Project config dirs (`.omp/`, `.claude/`, etc.)
3. User config dirs (`~/.omp/agent/`, etc.)
4. User home root (`~/lsp.json`)
5. Auto-detect from project markers + available binaries

## Keybindings Config (`keybindings.json`)

Keybindings are stored in `~/.omp/agent/keybindings.json`.

```json
{
  "app.interrupt": "escape",
  "app.exit": "ctrl+d",
  "app.thinking.cycle": "shift+tab",
  "app.model.cycleForward": "ctrl+p",
  "app.tools.expand": "ctrl+o"
}
```

**Key IDs use the format:** `app.<action>` or `tui.<action>`

**Key syntax:** `ctrl+x`, `alt+x`, `shift+x`, `ctrl+shift+x`, or arrays for multiple bindings: `["ctrl+left", "alt+left"]`

**Important app keybindings:**
- `app.interrupt` — Interrupt current operation (default: `escape`)
- `app.clear` — Clear screen or cancel (default: `ctrl+c`)
- `app.exit` — Exit application (default: `ctrl+d`)
- `app.thinking.cycle` — Cycle thinking level (default: `shift+tab`)
- `app.thinking.toggle` — Toggle thinking mode (default: `ctrl+t`)
- `app.model.cycleForward` — Cycle to next model (default: `ctrl+p`)
- `app.model.select` — Select model (default: `ctrl+l`)
- `app.tools.expand` — Expand tools (default: `ctrl+o`)
- `app.editor.external` — Open external editor (default: `ctrl+g`)
- `app.message.followUp` — Send follow-up message (default: `ctrl+enter`)
- `app.session.observe` — Observe subagent sessions (default: `ctrl+s`)
- `app.plan.toggle` — Toggle plan mode (default: `alt+shift+p`)
- `app.history.search` — Search history (default: `ctrl+r`)

Legacy keybinding names are automatically migrated to the new namespaced format on load.
