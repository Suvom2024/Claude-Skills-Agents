---
description: Check status of a usectl project
allowed-tools: ["mcp__usectl__list-projects", "mcp__usectl__get-project", "mcp__usectl__get-deploy-status", "mcp__usectl__get-database-status", "mcp__usectl__get-storage-status", "mcp__usectl__get-env-vars", "Bash"]
argument-hint: <project-name>
---

Check the status of a usectl project: $ARGUMENTS

1. If no project name is given, list all projects with list-projects and let the user choose.
2. Get full project details with get-project.
3. Get current deployment status with get-deploy-status.
4. If the project has a database, check get-database-status.
5. If the project has storage, check get-storage-status.
6. Present a clear summary: live URL, deployment state, database connection info, storage credentials, custom domains.
