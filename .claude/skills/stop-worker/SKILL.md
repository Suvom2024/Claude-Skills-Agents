---
description: Stop a single AIWFF worker by id. Default mode is soft (graceful); pass "hard" as a second argument for forceful termination. Use when the user says "stop worker w-xxx", "kill w-xxx", or invokes /aiwff:stop-worker <id> [hard|soft].
---

# Stop AIWFF Worker

Parse `$ARGUMENTS` as `<worker-id> [hard|soft]`. Default mode is `soft`.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force

$parts = "$ARGUMENTS" -split '\s+', 2
$workerId = $parts[0]
$mode = if ($parts.Count -ge 2 -and $parts[1] -in @('hard','soft')) { $parts[1] } else { 'soft' }

if (-not $workerId) {
    Write-Output "Usage: /aiwff:stop-worker <worker-id> [hard|soft]"
    return
}
Stop-AIWFWorker -WorkerId $workerId -Mode $mode
```

Confirm to the user which worker was stopped and in which mode. If the worker id wasn't found, say so.
