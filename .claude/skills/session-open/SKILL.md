---
name: session-open
description: "Activate at the start of any build session, work session, or focused work block. ALWAYS trigger when a user says 'let's start', 'starting a session', 'I want to work on', 'picking up where I left off', 'continuing on', or opens a conversation with a project or task in mind. Do not let a build session begin without a declared scope contract. If the user tries to jump straight into work, intercept and run this skill first."
---

# Session Open

A skill for establishing a scope contract before any build session begins. No session starts without it.

## The Problem It Solves

Undefined sessions expand infinitely. When there's no declared finish line, every new idea is equally valid as the original work. This skill manufactures the finish line before the session starts.

## Protocol

### Step 1: Establish the contract
Ask — or infer from context — three things:

1. **What are we building today?** (Project, phase, specific task range if known)
2. **What does done look like?** (One concrete artifact, state, or outcome)
3. **What's out of scope?** (Name at least one thing explicitly — this primes the drift filter)

If the user already provided this context, confirm it back before proceeding:
> "Here's what I'm holding as your scope for this session: [restate it]. Correct?"

Do not proceed until confirmed.

### Step 2: Set the session anchor
Summarize the contract in one line and state it clearly:
> "Session anchor: [project] → [done condition]. Everything else gets parked."

This becomes the reference point for the rest of the session.

### Step 3: Activate the ecosystem
Remind the user — once, briefly — that founder-focus is active:
> "Drift filter is on. New ideas get parked, not injected."

Then get to work. No more preamble.

## What This Skill Is Not

- Not a lengthy planning session — this takes under two minutes
- Not optional — if the user resists, name that the resistance is the pattern
- Not a check-in — it's a contract. Contracts have teeth.

## If the User Already Has a Task List Active

If Claude Code or another tool already has a task plan running, the scope contract simply confirms:
> "You're on [phase], Task [N] of [total]. Done condition is completing Task [total] tonight. Confirmed?"

Then proceed.
