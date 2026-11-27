---
description: View deploy logs for a usectl project
allowed-tools: ["mcp__usectl__get-deploy-logs", "mcp__usectl__get-deploy-status", "mcp__usectl__list-projects", "Bash"]
argument-hint: <project-name>
---

View deployment logs for: $ARGUMENTS

1. If no project name is given, list all projects and let the user choose.
2. Pull deploy logs with get-deploy-logs.
3. Analyze the output — if the deployment failed, identify the root cause and suggest a fix.
4. If the deployment succeeded, summarize key build steps and timing.
