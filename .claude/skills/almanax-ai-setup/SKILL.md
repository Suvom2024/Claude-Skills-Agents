---
name: setup
description: Connect Claude Code to Almanax and walk the user through getting an API key from the Almanax web app.
license: Apache-2.0
compatibility: Requires access to the hosted Almanax MCP server at https://mcp.almanax.ai and an Almanax API key.
metadata:
  author: Almanax
  distribution: claude-code-plugin
---

Help the user set up Almanax in Claude Code.

Workflow:
1. Explain that this plugin connects Claude Code to the hosted Almanax MCP server at `https://mcp.almanax.ai`.
2. If the user does not already have an Almanax API key, direct them to the Almanax web app at `https://app.almanax.ai`.
3. Tell them to sign in, open their organization settings, go to the `Account` tab, and create an API key in `API keys`.
4. If they want public documentation, point them to `https://docs.almanax.ai`.
5. Tell them to set the key in their shell before starting Claude Code:
   `export ALMANAX_API_KEY="their_api_key"`
6. If they want the key to persist across terminal sessions, tell them to add the same export line to their shell profile such as `~/.zshrc`.
7. Tell them to restart Claude Code after setting or changing the key so the Almanax MCP server reconnects with the updated credentials.
8. After restart, suggest a verification prompt such as `Use Almanax to get my recent security findings` or `Scan the current commit with Almanax`.

Important:
- Never ask the user to paste their API key into chat.
- Never store the API key in repository files.
- If the user reports authentication failures, suggest checking whether the key is expired, whether they copied it correctly, and whether their Almanax organization has API access enabled.
