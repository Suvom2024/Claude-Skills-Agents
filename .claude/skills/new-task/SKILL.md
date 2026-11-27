---
description: Create a new AIWFF task entry (does not spawn a worker). Use when the user wants to queue work for later, or invokes /aiwff:new-task <title> | <instruction> [| <workingDir>].
---

# Create AIWFF Task

Parse `$ARGUMENTS` as pipe-separated fields: `<title> | <instruction> | <workingDir>` (workingDir is optional). Pass them to `New-AIWFTask`.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force

$parts = "$ARGUMENTS" -split '\s*\|\s*', 3
$title       = $parts[0]
$instruction = if ($parts.Count -ge 2) { $parts[1] } else { '' }
$workingDir  = if ($parts.Count -ge 3) { $parts[2] } else { '' }

if (-not $title -or -not $instruction) {
    Write-Output "Usage: /aiwff:new-task <title> | <instruction> [| <workingDir>]"
    return
}

$tid = New-AIWFTask -Title $title -Instruction $instruction -WorkingDir $workingDir
"Created task: $tid"
```

If the cmdlet throws (e.g. policy block), report the error verbatim. Otherwise tell the user the new task id and remind them they can spawn a worker with `/aiwff:start-worker <id>`.
