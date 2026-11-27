---
description: Show full details for a single SimplyPrint printer — temperatures, current job, recent prints, errors
---

# Printer detail

Use the SimplyPrint `get_printer` tool to fetch the printer the user named (by name or ID).

Show:

- **Printer**: name, model, group, online/offline state.
- **Current job** (if printing): file name, percent done, ETA, layer, time elapsed, time remaining.
- **Temperatures**: hotend(s) actual/target, bed actual/target.
- **Filament**: loaded filament name, color, material, remaining length if known.
- **Recent activity**: last 3 print jobs (file, success/fail, duration).
- **Errors**: any active errors with timestamps.

If the user didn't specify which printer, list them with `list_printers` first and ask.

Use printer-friendly formatting (e.g., `210/210°C` for temps, `2h 14m` for durations). Don't dump raw JSON.
