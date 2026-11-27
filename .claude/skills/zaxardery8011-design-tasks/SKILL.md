---
description: List AIWFF tasks. Optionally filter by status (todo, running, done, failed). Use when the user asks "show my tasks", "what tasks are queued", "what's running", or invokes /aiwff:tasks.
---

# List AIWFF Tasks

Run the `Get-AIWFTasks` cmdlet in PowerShell to list AIWFF tasks. If the user provided a status filter as `$ARGUMENTS` (e.g. `todo`, `running`, `done`, `failed`), pass it via `-Status`.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force
Get-AIWFTasks -Status "$ARGUMENTS" | Select-Object id, title, status, created_at | Format-Table -AutoSize
```

If `$ARGUMENTS` is empty, omit the `-Status` parameter to list all tasks.

Show the user a concise table. If there are no tasks, say so plainly.
