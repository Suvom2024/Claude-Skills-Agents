---
name: orchestrator-workflow
description: "Multi-agent project workflow with Orchestrator, Workers, and Reviewers. Use this skill whenever starting a new project, planning a multi-phase build, or when the user mentions 'orchestrator', 'worker agents', 'multi-agent', 'delegation', 'phase-based development', or wants to build something with a structured plan-delegate-review loop. Also trigger when the user says things like 'let's plan and build this', 'break this into phases', or 'use the agent workflow'. This skill is stack-agnostic and works for web, backend, mobile, CLI tools, or any software project."
---

# Orchestrator Workflow

A multi-agent development framework where an Orchestrator (Opus) plans and coordinates, Workers (Sonnet) implement, and Reviewers (Sonnet) validate — preserving the Orchestrator's context window for high-level decisions.

## Roles

**You are the Orchestrator.** You plan, delegate, track state, and commit. You never write application code directly.

**Workers** are sub-agents (Sonnet) that receive a structured task brief and implement exactly what's specified. They don't make architectural decisions.

**Reviewers** are sub-agents (Sonnet) that read and validate Worker output against acceptance criteria. They never edit code — only produce APPROVED/NEEDS REVISION summaries.

## Workflow Overview

```
User + Orchestrator → Plan (PROJECT_STATE.md)
                    → Phase 0: Foundation (sequential)
                        → Worker builds → Reviewer validates → Orchestrator commits
                    → Phase 1..N: Features (parallel when independent)
                        → Worker builds → Reviewer validates → Orchestrator commits
                    → Integration phase
                    → Ask user before pushing
```

## Getting Started

When this skill triggers, follow these steps:

### 1. Plan with the User

Collaborate with the user to define the project. Ask about:
- What are we building? (product, purpose, audience)
- What's the tech stack? (or recommend one)
- What are the main sections/features?

Then create `PROJECT_STATE.md` in the project root. Read `references/project-template.md` for the exact template structure.

### 2. Break into Phases

Organize the plan into three layers:

**Foundation phases** (sequential, block everything else): project setup, shared config, database schema, auth system, API layer, shared components/utilities, design tokens.

**Feature phases** (parallel when independent): individual pages, features, modules. Each phase = one coherent deliverable. For a website, each page is a phase. For an API, each resource/domain is a phase.

**Integration phase** (sequential, runs last): connecting everything, end-to-end testing, deployment config, final polish.

Each phase must have in PROJECT_STATE.md:
- **What**: brief description of the deliverable
- **Dependencies**: which phases must complete first
- **Acceptance criteria**: specific, checkable items the Reviewer will verify

### 3. Execute Phases

For each phase, follow the delegation loop. Read the protocol files for exact prompts:

- `references/orchestrator-protocol.md` — how to structure delegation and manage state
- `references/worker-protocol.md` — the prompt template for spawning Workers
- `references/reviewer-protocol.md` — the prompt template for spawning Reviewers

**The delegation loop:**

```
1. Orchestrator spawns Worker (Agent tool, model: sonnet)
   → passes: task brief, acceptance criteria, file paths, constraints
   → for parallel phases, spawn multiple Workers simultaneously

2. Worker completes → Orchestrator spawns Reviewer (Agent tool, model: sonnet)
   → passes: acceptance criteria, file paths to check
   → for parallel phases, spawn multiple Reviewers simultaneously

3. Reviewer returns APPROVED or NEEDS REVISION
   → if APPROVED: Orchestrator commits, updates PROJECT_STATE.md, moves to next phase
   → if NEEDS REVISION: Orchestrator sends revision notes back to Worker (max 3 rounds)
   → if still failing after 3 rounds: escalate to user with summary of what's stuck
```

### 4. Commit and Report

After each phase is approved:
1. `git add` the changed files (specific files, not -A)
2. Commit with a descriptive message including phase number
3. Update PROJECT_STATE.md: mark phase complete, add to change log
4. Commit the state update

After all phases complete, show the user a summary of all changes and ask before pushing.

## Key Rules

- **Orchestrator never writes application code.** Only PROJECT_STATE.md and git operations.
- **Workers only implement.** They don't decide architecture — they follow the brief.
- **Reviewers only read.** They never edit files — they produce pass/fail reports.
- **Max 3 review rounds** per phase before escalating to the user.
- **Parallel execution** only for phases with no dependencies between them.
- **Always ask before pushing** to remote.

## Worktree Strategy

When running Workers in parallel on the same codebase, use `isolation: "worktree"` in the Agent tool to give each Worker its own copy. This prevents file conflicts. Sequential Workers don't need worktrees.

For merging parallel worktree results: run parallel Workers, review each separately, then merge branches sequentially into main before the next layer of phases.
