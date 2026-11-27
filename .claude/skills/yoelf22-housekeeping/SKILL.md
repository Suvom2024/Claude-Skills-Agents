---
name: houseKeeping
description: Commit and push any changes to the global Claude Code configuration repo at ~/.claude
user_invocable: true
---

Commit and push any changes to the global Claude Code configuration repo at ~/.claude.

## Instructions

1. Run `git -C ~/.claude status --short` to see what changed.
2. If there are no changes, tell the user everything is up to date and stop.
3. Show the user a brief summary of what changed (e.g. "updated settings.json, added new memory file").
4. Stage all changes: `git -C ~/.claude add -A`
5. Commit with a descriptive message summarizing what changed.
6. Push to origin: `git -C ~/.claude push`
7. Confirm success and show the commit hash.
