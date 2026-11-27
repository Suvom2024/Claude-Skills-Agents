---
name: attive-mcp-client-setup
description: Instructions for effectively using the Attive MCP tools (getGraphSchema, queryGraph, summarizeGraphQuery) to query workspace graph data. Use when the user is connected to the Attive MCP and wants to query their GTM data, write Cypher queries, explore their graph schema, or analyze call transcripts, deals, accounts, or other CRM data through the Attive Graph Explorer.
---

# Using the Attive MCP

## Setup (Claude Code plugin)

This plugin registers the **Attive** MCP server via [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) so the desktop app can complete browser OAuth.

1. Enable the **attive-mcp** plugin in Claude Code (`/plugin`).
2. **Custom MCP URL** (self-hosted or local): prefer overriding MCP config in your user or project `settings.json` / `.mcp.json` (same `npx` + `mcp-remote` + your URL pattern as in the plugin’s `.mcp.json`). When developing the plugin locally with `claude --plugin-dir ./attive-mcp-plugin`, edit the plugin root `.mcp.json` (e.g. `http://localhost:8788/mcp` while the runtime is running).
3. Run `/reload-plugins` after changing plugin files.
4. On first tool use, complete browser OAuth: sign in with **Google** (same email as your Attive account) and pick a workspace if you have several with MCP enabled.

**Requirements**

- Attive account with **Google** sign-in for OAuth.
- Workspace has **MCP enabled** (`mcpEnabled`).
- For HTTPS tunnels (ngrok, etc.), the runtime needs a correct public base URL for Google redirect URIs; see Attive docs for external MCP clients.

The Attive MCP server ("Attive Graph Explorer") exposes three tools scoped to the authenticated workspace's Neo4j graph database. The graph contains GTM data (accounts, deals, contacts, calls, emails, etc.) mapped from the user's connected systems (Salesforce, HubSpot, Gong, etc.).

## Tools

### `getGraphSchema`

Returns a markdown description of entities (node labels), their properties/types, and relationship patterns with directions. **Always call this first** before writing any Cypher.

### `queryGraph`

Executes a **read-only Cypher query**. Returns structured JSON. Use for:

- Counts, aggregations, filtering on structured fields
- Fetching specific records or relationships
- Any query needing raw tabular data

Results truncate at ~1000 records / 5MB. Large text fields may be trimmed.

### `summarizeGraphQuery`

Executes a Cypher query then passes results through AI summarization. Use for:

- Analyzing unstructured text (call transcripts, notes, email bodies)
- Filtering records by text content
- Summarizing large result sets or extracting themes/sentiment

## Tool Decision Tree

Before executing, follow this flow:

1. **Does the question reference text-heavy fields?** (transcripts, descriptions, notes, email bodies) → Use `summarizeGraphQuery`
2. **Could results exceed ~1000 records or ~5MB?** → Run a `COUNT` query first with `queryGraph`. If large, use `summarizeGraphQuery`
3. **Need exact numbers, dates, or structured output?** → Use `queryGraph`
4. **Need to filter by text content?** → Use `summarizeGraphQuery` with instruction like "Return a comma-separated list of IDs where [condition]", then follow up with `queryGraph` using those IDs
5. **If `queryGraph` returns a truncation warning** → Switch to `summarizeGraphQuery`

## Cypher Query Rules

### Construction basics

- **Read-only**: `CREATE`, `MERGE`, `SET`, `DELETE`, `REMOVE`, `DROP` are all rejected
- **Backtick-escape** identifiers with spaces: `` person.`first name` ``, `` (p:`some entity`) ``
- Use clear lowerCamel variable names; format with indentation and line breaks
- Use `toLower()` for case-insensitive comparisons
- Break heavy aggregations with `WITH`; avoid nested `count()` in `count()`

### NOT IN syntax

Cypher has no `NOT IN` operator. Negate the entire `IN` expression:

```cypher
-- Correct
WHERE NOT o.`Rev. Group` IN ['G1', 'G2']
-- Wrong (parser error)
WHERE o.`Rev. Group` NOT IN ['G1', 'G2']
```

### Datetime handling

All date fields are datetime type:

```cypher
-- Comparisons: use datetime() symmetrically
WHERE datetime(o.`Created Date`) >= datetime('2024-01-01T00:00:00')

-- Duration calculations: ALWAYS use duration.inDays()
duration.inDays(datetime(o.`Created Date`), datetime(o.`Close Date`)).days
-- Never use duration.between() with date() — causes precision loss

-- Current datetime
duration.inDays(datetime(o.`Created Date`), datetime()).days AS age_in_days
```

### NaN defense

Always guard against NaN in aggregations:

```cypher
WHERE NOT isNaN(value)
-- or
CASE WHEN isNaN(value) THEN 0 ELSE value END
```

### Entity lookup with full-text indexes

When searching by name, use fuzzy full-text search:

```cypher
CALL db.index.fulltext.queryNodes('{entity_type}_fulltext_idx', 'search term')
YIELD node, score
RETURN node.name AS name, score ORDER BY score DESC LIMIT 5
```

Index naming convention: `{entity_type_lowercase}_fulltext_idx` (e.g. `account_fulltext_idx`, `contact_fulltext_idx`).

- If scores are low (< 3.0 / 5.0) or matched names differ significantly, ask the user for clarification
- Not every question needs entity resolution — category/metric questions can skip lookup and query directly
- To discover available values: `MATCH (n:Account) WHERE n.industry IS NOT NULL RETURN DISTINCT n.industry LIMIT 100`

### Relationship patterns

- Always follow the direction declared in the schema: `(Source)-[REL_TYPE]->(Target)`
- Use variable-length paths for indirect relationships: `-[:REL_TYPE*0..n]->`
- Calls link to employees via: `(e:Employee)<-[:ATTENDED_BY|:HOSTED_BY]-(c:Call)`
- Topics link via: `(t:Topic)-[:MENTIONED_IN]->(turn:Turn)`

### Pre-execution checklist

Before running any query, validate against the schema:

1. Every node label exists
2. Every relationship type exists with correct direction
3. Every property name exists on the referenced label
4. Filters reference valid values

## Handling Ambiguity

- If the question is ambiguous, ask a structured clarifying question before querying
- If the schema doesn't contain a requested metric/entity, say so explicitly before asking clarifying questions
- For relative timeframes ("last quarter"), state your assumption and proceed
- Check if any provided context (memories, prior answers) resolves the ambiguity before asking

## Troubleshooting

- **`401` / `invalid_token`**: Complete MCP OAuth; ensure the client sends `Authorization: Bearer` from the Attive token flow.
- **`403` after Google**: Email not found in Attive or no MCP-enabled workspace.
- **Wrong workspace**: Re-authenticate and choose the correct workspace when prompted.
