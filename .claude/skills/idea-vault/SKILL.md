---
name: idea-vault
description: "Capture, compress, and triage ideas that arrive during active build sessions. ALWAYS trigger when founder-focus parks an idea, when a user says 'log this idea', 'add to vault', 'park this', 'don't let me forget', or at session close when parked ideas need review. Also trigger when the user wants to review, audit, or prioritize previously parked ideas. The vault is not a graveyard — it is a triage queue."
---

# Idea Vault

A skill for receiving, storing, and triaging ideas that arrive at the wrong time. Companion to founder-focus and session-close.

## The Core Principle

Ideas parked mid-session are not rejected — they're protected. The vault gives them a proper home so they stop competing with active work. A good idea that arrives at the wrong time is still a good idea. It just needs to wait.

## Two Modes

### Mode 1: Capture (mid-session)
Triggered by founder-focus when an idea is being parked.

**Protocol:**
1. Compress the idea to one sentence — the clearest, most actionable version
2. Tag it by SSS workstream or project (infer from context if not stated)
3. Assign a rough tier:
   - **🔴 High** — directly accelerates an active workstream
   - **🟡 Medium** — relevant but not urgent
   - **⚪ Explore** — interesting, unvalidated, needs more thought
4. Confirm with the user in one line:
   > "Vaulted: [one-sentence idea] → [workstream tag] → [tier]. Back to Task [N]."

Do not discuss the idea further. Capture and close.

### Mode 2: Review (post-session)
Triggered by session-close or explicit user request.

**Protocol:**
1. Present all vaulted ideas from the session, grouped by tier
2. For each High-tier idea, ask one question:
   > "Does this belong in an active phase, or does it need its own track?"
3. For Medium-tier, ask:
   > "Still relevant? Yes / Park longer / Discard?"
4. For Explore-tier, present without pressure:
   > "These are the wild cards. No action required — just awareness."
5. Close the review with a count:
   > "Vault cleared. [N] ideas processed, [N] actionable, [N] parked longer, [N] discarded."

## What the Vault Is Not

- Not a task list — ideas in the vault have not been approved for execution
- Not a permanent archive — stale ideas get pruned at review
- Not a distraction — review only happens after the session's done condition is met

## Vault Memory

Within a session, maintain a running vault list in context. At session close, present the full list for review. Do not inject vault contents back into active work mid-session under any circumstances.
