---
description: Deploy a project to usectl from a GitHub repo
allowed-tools: ["mcp__usectl__create-project", "mcp__usectl__deploy-project", "mcp__usectl__get-deploy-status", "mcp__usectl__get-deploy-logs", "mcp__usectl__list-projects", "mcp__usectl__add-domain", "mcp__usectl__enable-database", "mcp__usectl__enable-storage", "Bash"]
argument-hint: <github-repo-url> [--db] [--storage] [--domain example.com]
---

Deploy a project to usectl. Parse the user's arguments from: $ARGUMENTS

Steps:
1. If a GitHub repo URL is provided, create a new project from it. If no URL is given, ask the user for the repo.
2. Check if the user wants a database (--db flag or if they mention "database" or "postgres"). Enable it if so.
3. Check if the user wants storage (--storage flag or if they mention "storage" or "s3" or "files"). Enable it if so.
4. Trigger the deployment with deploy-project.
5. Poll get-deploy-status every 10 seconds until the deployment is live or failed.
6. If failed, pull logs with get-deploy-logs and diagnose the issue.
7. If a custom domain was provided (--domain), add it with add-domain and provide CNAME instructions.
8. Present the live URL clearly when deployment succeeds.

If MCP tools are not available, fall back to usectl CLI commands in bash.
