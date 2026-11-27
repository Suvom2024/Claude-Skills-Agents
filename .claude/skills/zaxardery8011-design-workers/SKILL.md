---
description: List active AIWFF workers and whether they are alive. Use when the user asks "show workers", "what's running", "list active sessions", or invokes /aiwff:workers.
---

# List AIWFF Workers

Run `Get-AIWFWorkers` to enumerate active workers. If `$ARGUMENTS` contains `refresh`, pass `-Refresh` to prune dead workers first.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force
$refresh = "$ARGUMENTS" -match 'refresh'
if ($refresh) { Get-AIWFWorkers -Refresh | Format-Table -AutoSize }
else          { Get-AIWFWorkers          | Format-Table -AutoSize }
```

Show the user the worker id, pid, task id, alive flag, and start time. Highlight any worker where `Alive` is false.
