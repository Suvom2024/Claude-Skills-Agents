---
name: rollback
description: Roll back to a previous checkpoint created by /checkpoint
argument-hint: [checkpoint-name]
allowed-tools: [Bash(git tag:*), Bash(git log:*), Bash(git rev-parse:*), Bash(git diff:*), Bash(git status:*), Bash(git stash:*), Bash(git checkout:*), Bash(git reset:*)]
---

# Rollback

Restore the working tree to a previous checkpoint.

## Arguments

Optional checkpoint name or partial match: $ARGUMENTS

## Context

- Current branch: !`git branch --show-current 2>/dev/null`
- HEAD commit: !`git log --oneline -1 2>/dev/null`
- Uncommitted changes: !`git status --short 2>/dev/null`
- Available checkpoints (newest first): !`git tag --list 'claude-checkpoint/*' --sort=-creatordate 2>/dev/null`

## Instructions

1. If no checkpoints exist, tell the user and stop.
2. If the user provided a name:
   - Search for a checkpoint tag matching the name (partial match is fine, e.g., "refactor" matches "claude-checkpoint/2026-03-19-1430-before-refactor").
   - If multiple tags match, list them and ask the user to pick one.
   - If none match, list available checkpoints and ask the user to choose.
3. If no name was provided:
   - List all available checkpoints with their timestamps and the commit they point to.
   - Ask the user which one to roll back to.
4. Before rolling back, show the user:
   - The checkpoint they selected and its commit
   - What will change: `git diff <checkpoint-tag> HEAD --stat`
   - Whether there are uncommitted changes that will be lost
5. Ask for explicit confirmation before proceeding. Do not proceed without a "yes."
6. To roll back:
   - If there are uncommitted changes, stash them first with message "auto-stash before rollback to <tag-name>" and tell the user.
   - Run `git reset --hard <tag-name>` to move HEAD and working tree to the checkpoint.
7. After rollback, confirm what happened and remind the user that:
   - Their stash is available via `git stash pop` if they want the uncommitted changes back.
   - Commits between the checkpoint and where they were are not lost — they're still in the reflog and can be recovered with `git reflog`.

## Rules

- Never roll back without explicit user confirmation.
- Always stash uncommitted work before a hard reset.
- Always inform the user how to recover if they change their mind.
