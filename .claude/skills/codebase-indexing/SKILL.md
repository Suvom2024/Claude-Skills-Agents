---
name: codebase-indexing
description: |
  This skill should be used when srclight MCP tools are available and the user asks to
  "search for code", "find a function", "who calls this", "what implements this interface",
  "what breaks if I change this", "find dead code", "show me the call graph",
  "what changed recently", "who wrote this code",
  or any task requiring structural code understanding beyond simple text search.
  Also activates when the user mentions "srclight", "code indexing", "symbol search",
  "call graph", "type hierarchy", "git hotspots", or "blame".

  <example>
  Context: User wants to understand a function's usage
  user: "Who calls the parseConfig function?"
  assistant: "I'll use srclight's get_callers tool to trace all call sites."
  <commentary>Structural code query — srclight provides call graph data that grep cannot.</commentary>
  </example>

  <example>
  Context: User is about to refactor
  user: "What would break if I changed the Database class?"
  assistant: "Let me check dependents and callers with srclight before making changes."
  <commentary>Impact analysis requires graph traversal, not text search.</commentary>
  </example>

  <example>
  Context: User wants to find code by concept
  user: "Find the code that handles authentication"
  assistant: "I'll use hybrid_search to find authentication-related symbols by both name and meaning."
  <commentary>Semantic search finds conceptually related code even when naming differs.</commentary>
  </example>
version: 1.0.0
---

# Structural Code Intelligence with Srclight

Srclight provides deep code indexing via MCP tools — tree-sitter parsing, SQLite FTS5 search,
call graphs, type hierarchies, git intelligence, and optional semantic embeddings. It sees
code structure, not just text.

## Session Protocol

Start every session where srclight tools are available:

1. Call `codebase_map()` — orient to project structure, languages, symbol counts
2. Call `list_projects()` if working across multiple repos

## When to Use Srclight vs Built-in Tools

- **Grep/Glob**: Simple text search, finding files by name, exact string matching
- **Srclight**: Symbol-aware search, call graphs, type hierarchies, impact analysis, semantic search, git intelligence, dead code detection

## Tool Selection

### Search (start here)

| Need | Tool |
|------|------|
| Find code by name or concept | `hybrid_search(query)` |
| Keyword-only search | `search_symbols(query)` |
| Find by meaning (natural language) | `semantic_search(query)` |
| Full source of a symbol | `get_symbol(name)` |
| Quick signature check | `get_signature(name)` |
| List symbols in a file | `symbols_in_file(path, project)` |

### Graph Navigation

| Need | Tool |
|------|------|
| Who calls this function? | `get_callers(symbol, project)` |
| What does this function call? | `get_callees(symbol, project)` |
| What breaks if I change this? | `get_dependents(symbol, project)` |
| What implements this interface? | `get_implementors(interface, project)` |
| Tests covering a symbol | `get_tests_for(symbol, project)` |
| Class inheritance tree | `get_type_hierarchy(name, project)` |

### Git Intelligence

| Need | Tool |
|------|------|
| Who last changed this & why | `blame_symbol(symbol, project)` |
| Recent commit activity | `recent_changes(project=project)` |
| Bug-prone files (churn) | `git_hotspots(project=project)` |
| Uncommitted WIP | `whats_changed(project=project)` |
| Commit history for a symbol | `changes_to(symbol, project)` |

### Code Quality

| Need | Tool |
|------|------|
| Find unused/dead code | `find_dead_code(project)` |
| Search for code patterns (regex) | `find_pattern(pattern, project)` |
| What does this file import? | `find_imports(path, project)` |

### Build & Platform

| Need | Tool |
|------|------|
| Build targets and deps | `get_build_targets(project)` |
| Platform-specific code | `get_platform_variants(symbol, project)` |
| All platform conditionals | `platform_conditionals(project)` |

### Meta

| Need | Tool |
|------|------|
| Index freshness | `index_status()` |
| Embedding coverage | `embedding_status(project)` |
| Trigger reindex | `reindex()` |
| Project overview | `codebase_map()` |
| List all projects | `list_projects()` |

## The `project` Parameter

In workspace mode (multi-repo), many tools accept an optional `project` parameter:
- **Omit it** to search across ALL projects simultaneously
- **Pass it** to filter results to one specific repo
- Graph tools and git tools REQUIRE `project` in workspace mode

## Workflows

### Before Refactoring
1. `get_callers(symbol)` — find all call sites
2. `get_dependents(symbol, transitive=True)` — full blast radius
3. `get_tests_for(symbol)` — verify test coverage exists
4. Make changes, then verify tests still pass

### Understanding New Code
1. `codebase_map()` — project overview
2. `hybrid_search("what you're looking for")` — find relevant code
3. `get_symbol(name)` — read the full source
4. `get_callees(symbol)` — understand what it uses
5. `get_callers(symbol)` — understand who uses it

### Finding Root Causes
1. `blame_symbol(symbol)` — who changed this and why
2. `changes_to(symbol)` — full commit history
3. `git_hotspots()` — identify frequently-changed files
4. `get_callers(symbol)` — trace from symptom to cause

## Supported Languages

Python, JavaScript/TypeScript, C, C++, C#, Java, Kotlin, Go, Swift, Dart, PHP

## Indexing

If a project is not yet indexed, guide the user to run:

```bash
# Single repo
srclight index /path/to/repo

# With semantic embeddings (requires Ollama)
srclight index /path/to/repo --embed qwen3-embedding

# Multi-repo workspace
srclight workspace add /path/to/repo -w my-workspace
srclight workspace index -w my-workspace --embed qwen3-embedding
```
