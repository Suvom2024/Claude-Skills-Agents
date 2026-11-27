---
name: session-close
description: "Activate at the end of any build session to verify completion, generate a status entry for Operator, and open the idea-vault for post-session review. ALWAYS trigger when a user says 'wrapping up', 'done for now', 'session over', 'shutting down', 'calling it', or signals they are stopping work. Do not let a session end without a verified close. If the done condition from session-open was not met, name it clearly before closing."
---

# Session Close

A skill for closing build sessions with verification, honest assessment, and proper handoff. Companion to session-open and idea-vault.

## The Problem It Solves

Sessions that end without closure leave state ambiguous. The next session starts with unclear footing — what was finished, what wasn't, what the next decision is. This skill generates a clean handoff every time.

## Protocol

### Step 1: Verify against the scope contract
Retrieve the session anchor declared at open. Ask directly:
> "Session anchor was: [done condition]. Did we hit it?"

Three possible outcomes:

**✅ Fully shipped** — confirm and proceed to Step 2
**⚠️ Partially shipped** — name exactly what was completed and what remains, no judgment
**❌ Not shipped** — name it plainly:
> "The done condition wasn't met. That's the data. What blocked it?"

One honest sentence on the blocker. Don't dwell. Move on.

### Step 2: Generate the Operator status entry
Produce a one-line status update formatted for Operator:

> **[Project] | [Phase] | Task [N]/[total] | Status: [Complete / In Progress / Blocked] | Next: [one decision or action]**

This entry is the handoff. It's what future-you reads when picking this track back up.

### Step 3: Open the idea-vault
Only now — after the done condition is verified — open the vault for review.
> "Session closed. You parked [N] ideas. Want to review them now or next session?"

If the user wants review now, hand off to idea-vault's review mode.
If not, confirm they're saved and close clean.

### Step 4: Close the loop
End with the count that matters:
> "[N] tasks completed. [N] ideas vaulted. Session closed."

That's it. No motivational closer. The work speaks.

## What This Skill Is Not

- Not a retrospective — that's a different conversation for a different time
- Not a guilt mechanism — partial completion is data, not failure
- Not optional — an unclosed session is an open loop that costs cognitive overhead

## The Honest Close

If a session ends with nothing shipped, this skill still closes it cleanly. The Operator entry reflects reality. The vault still gets processed. The next session still starts with a scope contract. The system holds even when the session doesn't.
