---
description: Show a quick status report of all printers in the SimplyPrint farm — what's printing, what's idle, what's errored
---

# Farm status report

Use the `list_printers` SimplyPrint tool to get every printer in the user's organization.

Group the results by state:

1. **Printing** — show printer name, file being printed, percent complete, ETA, hotend/bed temps.
2. **Idle / ready** — show printer name and last activity if available.
3. **Errored / offline** — show printer name and the error reason.
4. **Paused** — show printer name and reason if available, plus how long it's been paused.

Sort each group by printer name. If the farm has groups defined, group by SimplyPrint groups first, then by state inside each group.

End with a one-line summary: total printers, how many are printing, how many idle, how many in trouble.

Keep the output compact — this is meant for a quick glance, not a full dashboard.
