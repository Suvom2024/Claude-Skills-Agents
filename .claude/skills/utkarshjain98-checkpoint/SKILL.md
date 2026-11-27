---
name: checkpoint
description: Create a named git checkpoint (lightweight tag) to save your current state during a session
argument-hint: [name]
allowed-tools: [Bash(git tag:*), Bash(git log:*), Bash(git rev-parse:*)]
---

# Checkpoint

Create a save point in the current git repo so the user can roll back if needed.

## Arguments

Optional checkpoint name: $ARGUMENTS

## Context

- Git root: !`git rev-parse --show-toplevel 2>/dev/null || echo "NOT A GIT REPO"`
- Current branch: !`git branch --show-current 2>/dev/null`
- HEAD commit: !`git log --oneline -1 2>/dev/null`
- Uncommitted changes: !`git status --short 2>/dev/null`
- Existing checkpoints: !`git tag --list 'claude-checkpoint/*' --sort=-creatordate 2>/dev/null | head -10`

## Instructions

1. If not in a git repo, tell the user and stop.
2. If there are uncommitted changes, warn the user: "You have uncommitted changes that won't be included in this checkpoint. The checkpoint will point to the last commit." Do not commit for them.
3. Create a lightweight git tag at HEAD with the format:
   `claude-checkpoint/<YYYY-MM-DD-HHMM>-<name>`
   - Use the current date and time for the timestamp.
   - If the user provided a name, use it (slugified: lowercase, hyphens for spaces, alphanumeric only).
   - If no name was provided, use `unnamed`.
   - Example: `claude-checkpoint/2026-03-19-1430-before-refactor`
4. Confirm the checkpoint was created. Show the tag name and the commit it points to.

## Rules

- Lightweight tags only. No annotated tags.
- Do not commit, stash, or modify the working tree in any way.
- If a tag with the exact same name already exists, append a numeric suffix (e.g., `-2`, `-3`).
