---
name: setup
description: |
  Set up srclight for code indexing. Install, index a project, configure embeddings,
  and verify the MCP connection.
argument-hint: [path-to-repo]
allowed-tools: [Bash, Read, Glob]
version: 1.0.0
---

# Set Up Srclight

Install srclight, index a project, and verify the MCP tools are working.

## Step 1: Check Installation

```bash
which srclight || pip install srclight
srclight --version
```

If Python 3.11+ is not available, suggest `uvx srclight` (runs without install via uv).

## Step 2: Index the Project

Parse the arguments. If a path was provided, use it. Otherwise, use the current working directory.

```bash
srclight index $PATH
```

Report the results: files scanned, symbols indexed, languages detected.

## Step 3: Optional — Semantic Embeddings

Ask if the user wants natural language search (e.g., "find authentication code" instead of exact names).

If yes, check for Ollama:

```bash
curl -s http://localhost:11434/api/tags | head -5
```

If Ollama is available:

```bash
srclight index $PATH --embed qwen3-embedding
```

If not, suggest installing Ollama or using an API provider:

```bash
# OpenAI-compatible
export OPENAI_API_KEY=your-key
srclight index $PATH --embed openai:text-embedding-3-small

# Cohere
export COHERE_API_KEY=your-key
srclight index $PATH --embed embed-v4.0
```

## Step 4: Start MCP Server

For Claude Code, the plugin's `.mcp.json` handles this automatically via stdio. For manual verification:

```bash
srclight serve --transport stdio
```

Or for SSE (multi-client):

```bash
srclight serve --transport sse --port 8742
```

## Step 5: Verify

Call `codebase_map()` via MCP to confirm tools are working. Report the project stats to the user.

## Multi-Repo Workspace

For indexing multiple repos together:

```bash
srclight workspace add /path/to/repo1 -w my-workspace
srclight workspace add /path/to/repo2 -w my-workspace
srclight workspace index -w my-workspace --embed qwen3-embedding
srclight serve --workspace my-workspace --transport stdio
```

## Troubleshooting

- **"srclight not found"**: Install with `pip install srclight` or use `uvx srclight`
- **Embedding errors**: Ensure Ollama is running (`ollama serve`) or API key is set
- **MCP tools not showing**: Restart Claude Code after plugin installation
- **Stale index**: Run `srclight index` again or call `reindex()` via MCP
