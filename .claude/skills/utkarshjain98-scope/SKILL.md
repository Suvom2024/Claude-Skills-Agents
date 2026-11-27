---
name: scope
description: Analyze the blast radius of changing a function, class, or file before modifying it
argument-hint: <function, class, or file>
allowed-tools: [Read, Glob, Grep, Bash(git log:*), Bash(git blame:*)]
---

# Scope

Analyze the blast radius of a proposed change to understand what might break.

## Arguments

The target to analyze: $ARGUMENTS

## Context

- Git root: !`git rev-parse --show-toplevel 2>/dev/null || echo "NOT A GIT REPO"`
- Project languages: !`find . -maxdepth 3 -name "*.py" -o -name "*.ts" -o -name "*.js" -o -name "*.go" -o -name "*.rs" -o -name "*.rb" -o -name "*.java" 2>/dev/null | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -5`

## Instructions

### Step 1: Identify the target

Parse the user's argument. It could be:
- A function or method name (e.g., `authenticate`, `User.save`)
- A class or type name (e.g., `AuthService`)
- A file path (e.g., `src/auth.py`)

If ambiguous, use Grep to find the definition and confirm with the user.

### Step 2: Find the definition

Locate where the target is defined. Read the file to understand its signature, return type, and behavior.

### Step 3: Find all direct dependents

Use Grep to find every file that references the target:
- Imports or requires the module
- Calls the function
- Instantiates the class
- Inherits from the class
- References the type in annotations

### Step 4: Categorize dependents

Group the results:

- **Direct callers** — functions/methods that call the target
- **Importers** — files that import but may not directly call (re-exports, type-only imports)
- **Tests** — test files that exercise the target
- **Subclasses/implementors** — classes that extend or implement the target

### Step 5: Assess change frequency

Use `git log` to check:
- How often the target has been modified (last 20 commits touching it)
- Who last modified it and when
- Whether it's been stable or actively changing

### Step 6: Report

Present a concise summary:

```
Scope: authenticate() in src/auth/service.py

Direct callers (4):
  src/api/login.py:45       — login_handler()
  src/api/oauth.py:112      — oauth_callback()
  src/middleware/auth.py:23  — require_auth()
  src/cli/auth.py:67        — cli_login()

Tests (2):
  tests/test_auth_service.py
  tests/integration/test_login.py

Subclasses: none

Last modified: 2026-03-10 by utkarsh (stable — 3 changes in last 6 months)
```

## Rules

- Do not modify any files. This is a read-only analysis.
- Be thorough with Grep — search for the function name, class name, and any aliases (re-exports, renamed imports).
- If the target has more than 20 direct callers, summarize by directory rather than listing every one.
- Flag any circular dependencies discovered during the analysis.
