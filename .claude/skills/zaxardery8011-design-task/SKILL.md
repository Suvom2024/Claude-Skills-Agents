---
description: Show details of a single AIWFF task by id. Use when the user asks about a specific task ("show task t-abc", "what's in t-123") or invokes /aiwff:task <id>.
---

# Show AIWFF Task

Run the `Get-AIWFTask` cmdlet to fetch one task. The task id comes from `$ARGUMENTS`.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force
Get-AIWFTask -TaskId "$ARGUMENTS" | ConvertTo-Json -Depth 4
```

Summarize the task for the user: title, status, working directory, and result summary if present. If the task id is missing or not found, tell the user.
