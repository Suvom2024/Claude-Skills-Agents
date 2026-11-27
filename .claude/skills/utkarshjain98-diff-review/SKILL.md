---
name: diff-review
description: Self-review uncommitted changes before committing — check for bugs, edge cases, and missing tests
argument-hint: [files...]
allowed-tools: [Read, Glob, Grep, Bash(git diff:*), Bash(git status:*), Bash(git log:*)]
---

# Diff Review

Review uncommitted changes as if you were a careful code reviewer, before they get committed.

## Arguments

Optional file list to restrict the review: $ARGUMENTS

## Context

- Current branch: !`git branch --show-current 2>/dev/null`
- Staged changes: !`git diff --cached --stat 2>/dev/null`
- Unstaged changes: !`git diff --stat 2>/dev/null`
- Untracked files: !`git ls-files --others --exclude-standard 2>/dev/null`

## Instructions

### Step 1: Gather the diff

If the user specified files, get the diff for those files only. Otherwise, get the full diff of all uncommitted changes (staged + unstaged):

- `git diff HEAD` for the combined diff
- If there are also untracked files, read those in full since they're entirely new

If there are no changes, tell the user and stop.

### Step 2: Read surrounding context

For each changed file, read enough of the surrounding code to understand the context — not just the diff hunks. Focus on:
- The function or class containing each change
- Any imports or type definitions referenced by the changed code

### Step 3: Review for issues

Check each change against these categories, in order of severity:

**Correctness**
- Off-by-one errors, wrong comparison operators, inverted conditions
- Null/undefined/None handling — can any new code path receive a nil value unexpectedly?
- Resource leaks — opened files, connections, or locks that aren't closed on all paths
- Race conditions if concurrent access is possible
- Error cases — does the change handle failure paths from functions it calls?

**Edge cases**
- Empty inputs, zero values, negative numbers, very large inputs
- Boundary conditions at the edges of loops or ranges
- Unicode, special characters, or encoding issues in string handling

**Consistency**
- Does the change match the patterns used elsewhere in the same file?
- Are new variables/functions named consistently with the existing code?
- If a pattern was changed in one place, was it changed everywhere it needs to be?

**Missing tests**
- Are there test files for the changed source files?
- Do existing tests cover the new/changed behavior, or are new tests needed?
- Were any existing tests invalidated by the change but not updated?

### Step 4: Report

If no issues found:
```
Diff review: no issues found in 3 files (47 lines changed)
```

If issues found, report them concisely:

```
Diff review: 2 issues in 3 files (47 lines changed)

1. Bug: src/auth.py:45 — authenticate() returns None when token is expired,
   but the caller at src/api/login.py:23 doesn't check for None before
   accessing .user_id

2. Missing test: src/auth.py — new refresh_token() path has no test coverage.
   Existing tests in tests/test_auth.py only cover the happy path.
```

Include the file path, line number, and enough context that the user can act on each issue without re-reading the diff.

## Rules

- Do not modify any files. This is a read-only review.
- Focus on real bugs and missing coverage, not style or formatting.
- Do not flag issues in code that wasn't changed — only review the diff.
- Be specific. "This might have a bug" is not helpful. Point to the exact line and explain what goes wrong.
- If the change is trivially correct (e.g., a string change, a version bump), say so briefly and don't over-analyze.
