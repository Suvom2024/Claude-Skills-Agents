---
description: Stop every active AIWFF worker. Destructive — confirm with the user before running unless they explicitly said "kill all" / "stop everything". Use for /aiwff:stop-all.
---

# Stop All AIWFF Workers

This is a destructive operation. Before running, confirm the user actually wants to stop **every** worker. If they have already explicitly said so ("kill all", "stop everything", "/aiwff:stop-all"), proceed without further prompting.

```powershell
Import-Module "$env:AIWF_ROOT\brain\scripts\aiwf.psm1" -Force
Stop-AIWFAllWorkers
```

After running, report how many workers were stopped (the cmdlet's return value or stdout).
