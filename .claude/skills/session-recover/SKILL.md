---
name: session-recover
description: "Handle interrupted, incomplete, or unexpectedly ended build sessions. ALWAYS trigger when a user says 'picking up where I left off', 'resuming', 'continuing from yesterday', 'where were we', 'session got interrupted', 'something came up', or when a new session opens with an active project that has no clean close. Also trigger automatically when an external blocker (infrastructure, tools, environment) forces a session to stop mid-execution. Fires in two moments: at interruption to snapshot state, and at resumption to reconstruct it. Runs before session-open at resumption."
---

# Session Recover

A skill for handling the gap between sessions. Fires at interruption and at resumption. Its only job is to make the gap disappear.

## The Problem It Solves

Sessions that end unexpectedly leave state ambiguous. No clean close means no Operator entry, no vault review, no verified done condition. The next session starts fuzzy — partial memory, unclear footing, wasted time reconstructing what should have been preserved.

This skill captures the minimum necessary state at interruption and reconstructs it perfectly at resumption.

## The Minimum Necessary State

Four fields. Nothing more.

1. **Task** — exact task number and total (e.g. Task 2/16)
2. **Partial state** — what was in progress, what exists, what doesn't yet
3. **Next decision** — the single most important thing to resolve when resuming
4. **Blocker** — what caused the interruption, if known

Everything else can be inferred. These four cannot.

## Two Modes

---

### Mode 1: Snapshot (at interruption)

Triggered when a session ends unexpectedly — external blocker, tool failure, environment issue, or any stop that bypasses session-close.

**Protocol:**

**Step 1: Capture the four fields**
Extract from current context:
> "Capturing recovery snapshot before we lose context."

```
RECOVERY SNAPSHOT
-----------------
Project: [project name]
Phase: [current phase]
Task: [N]/[total]
Partial state: [what exists, what was in progress]
Next decision: [the one thing to resolve at resumption]
Blocker: [what stopped the session]
Timestamp: [now]
```

**Step 2: Write it somewhere durable**
Direct the user to paste this into one of:
- The project's CLAUDE.md (preferred — Claude Code reads it automatically)
- A `recovery.md` file in the project root
- Their notes app as a last resort

> "Paste this into CLAUDE.md under a RECOVERY section. Claude Code will read it when you resume."

**Step 3: Acknowledge the blocker honestly**
One line on the blocker — no dwelling:
> "Blocker: [cause]. Resume when resolved. State is preserved."

Close cleanly. Do not attempt session-close. A snapshot is not a close — it's a pause.

---

### Mode 2: Reconstruct (at resumption)

Triggered at the start of a new session when an unresolved snapshot exists. Runs before session-open.

**Protocol:**

**Step 1: Read the snapshot**
Locate and read the recovery snapshot from CLAUDE.md or recovery.md. If none exists, ask:
> "Was the last session interrupted? If so, where did it stop?"

**Step 2: Reconstruct and brief**
Present the state back clearly — like a Chief of Staff handing off a briefing:

> "Last session recovery:
> — Project: [name] | Phase: [phase]
> — Stopped at Task [N]/[total]
> — In progress: [partial state]
> — Blocker was: [cause] — resolved? Yes / No
> — First action on resume: [next decision]
> Ready to continue?"

**Step 3: Confirm blocker resolution**
If the blocker hasn't been resolved, do not resume execution:
> "Blocker is still active: [cause]. Resuming now would re-hit the same wall. Resolve first, then resume."

If resolved, hand off to session-open with the scope contract pre-populated from the snapshot. The user confirms, not re-declares.

**Step 4: Clear the snapshot**
Once the session resumes cleanly, mark the snapshot resolved in CLAUDE.md:
> "Recovery snapshot cleared. Session active."

---

## What This Skill Is Not

- Not a replacement for session-close — a snapshot is a pause, not a close
- Not a full state archive — it captures the minimum, not everything
- Not triggered by clean sessions — if session-close ran, this skill has nothing to do

## The Ecosystem Position

```
session-open → [active work] → session-close     ← clean path
session-open → [active work] → session-recover   ← interrupted path
session-recover → session-open → [resume work]   ← recovery path
```

session-recover fills the gap that no other skill covers. It is the safety net under the entire loop.
