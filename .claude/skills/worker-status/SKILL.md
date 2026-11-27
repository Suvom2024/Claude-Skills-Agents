---
description: Show recent progress / status snapshot for a single AIWFF worker by id. Use when the user asks "what's worker w-xxx doing", "status of w-xxx", or invokes /aiwff:worker-status <id>.
---

# AIWFF Worker Status

Run `Get-AIWFWorkerStatus` for the worker id in `$ARGUMENTS`.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force

$workerId = "$ARGUMENTS".Trim()
if (-not $workerId) {
    Write-Output "Usage: /aiwff:worker-status <worker-id>"
    return
}
Get-AIWFWorkerStatus -WorkerId $workerId | ConvertTo-Json -Depth 4
```

Summarize for the user: alive yes/no, current task, last activity timestamp, any recent output. If the worker id isn't found, say so.
