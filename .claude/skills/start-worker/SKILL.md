---
description: Spawn an AIWFF worker for an existing task id. Use when the user says "start worker for t-xxx", "run task t-xxx", or invokes /aiwff:start-worker <task-id>.
---

# Start AIWFF Worker

Run `Start-AIWFWorker` for the task id supplied in `$ARGUMENTS`.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force

$taskId = "$ARGUMENTS".Trim()
if (-not $taskId) {
    Write-Output "Usage: /aiwff:start-worker <task-id>"
    return
}
Start-AIWFWorker -TaskId $taskId
```

Tell the user the worker has been started for the given task id. If the cmdlet errors (task not found, queue full, etc.), surface the message.
