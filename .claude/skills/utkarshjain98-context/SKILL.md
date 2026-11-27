---
name: context
description: Quick project orientation — summarize the stack, structure, and key patterns for a new session
argument-hint:
allowed-tools: [Read, Glob, Grep, Bash(git log:*), Bash(wc:*), Bash(find:*)]
---

# Context

Generate a quick orientation summary of the current project.

## Context

- Working directory: !`pwd`
- Git root: !`git rev-parse --show-toplevel 2>/dev/null || echo "NOT A GIT REPO"`
- CLAUDE.md: !`cat "$(git rev-parse --show-toplevel 2>/dev/null || pwd)/CLAUDE.md" 2>/dev/null || echo "(none)"`

## Instructions

### Step 1: Identify the project root

Use the git root if available, otherwise the current working directory.

### Step 2: Gather project signals

Read the following files if they exist at the project root (do not fail if any are missing):

- `package.json` — name, scripts, key dependencies
- `pyproject.toml` or `setup.py` — project name, dependencies, tool config
- `Cargo.toml` — crate name, dependencies
- `go.mod` — module name, Go version
- `Gemfile` — Ruby dependencies
- `Makefile` — available targets
- `docker-compose.yml` or `Dockerfile` — containerization
- `.github/workflows/` — CI/CD setup
- `tsconfig.json` — TypeScript configuration
- `README.md` — project description (first 50 lines)

### Step 3: Map the directory structure

List the top-level directories and key subdirectories (2 levels deep max). Identify which directories contain source code, tests, config, docs, and scripts.

### Step 4: Identify key patterns

From the files read, determine:
- **Language & framework** — e.g., Python/FastAPI, TypeScript/Next.js, Rust/Actix
- **Package manager** — npm, pnpm, yarn, pip, poetry, cargo, etc.
- **Test framework** — and how to run tests
- **Build/run commands** — how to build, start, and develop
- **Entry points** — main files, route definitions, CLI entry points
- **CI/CD** — what runs on push/PR

### Step 5: Check recent activity

Use git log to show:
- Last 5 commits (one-line)
- Most recently modified source files

### Step 6: Report

Present a concise summary:

```
Project: my-app
Stack:   TypeScript / Next.js 14 / Prisma / PostgreSQL
Package: pnpm
Tests:   vitest (pnpm test)
Build:   pnpm build
Dev:     pnpm dev (port 3000)

Structure:
  src/app/       — Next.js app router pages
  src/lib/       — shared utilities and DB client
  src/components — React components
  prisma/        — schema and migrations
  tests/         — vitest test files

CI: GitHub Actions — lint, typecheck, test on push

Recent activity:
  a1b2c3d  fix: handle null user in auth middleware
  d4e5f6g  feat: add password reset flow
  h7i8j9k  refactor: extract email service
  ...
```

If a CLAUDE.md exists, note that and briefly mention what it covers, but do not repeat its contents.

## Rules

- Do not modify any files. This is a read-only analysis.
- Keep the output concise. This is an orientation, not documentation.
- If the project is a monorepo, identify the top-level packages/workspaces and summarize each briefly.
- If you cannot determine something (e.g., no CI config found), omit it rather than guessing.
