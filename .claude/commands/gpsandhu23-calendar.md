---
description: View schedule, find free time, prep for meetings with cross-tool context
argument-hint: "[today | tomorrow | this-week | next-free | prep <meeting>]"
---

# /calendar

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

View your schedule, find free time, and prep for meetings with context from email, Slack, and issue trackers. Read-only — does not create or modify calendar events.

## Usage

```
/calendar
/calendar today
/calendar tomorrow
/calendar this-week
/calendar next-free
/calendar prep "Q2 Planning"
```

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                       CALENDAR                                   │
├─────────────────────────────────────────────────────────────────┤
│  STANDALONE (always works)                                       │
│  ✓ You describe: your meetings or paste your schedule           │
│  ✓ I organize: timeline, free blocks, meeting prep              │
│  ✓ Read-only — never creates or modifies events                 │
├─────────────────────────────────────────────────────────────────┤
│  SUPERCHARGED (when you connect your tools)                      │
│  + Calendar: auto-pull events with attendees and descriptions   │
│  + Email: recent threads with meeting attendees                  │
│  + Chat: recent Slack discussions with attendees                 │
│  + Issue tracker: related issues for meeting context             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Modes

### `today` / `tomorrow` / `this-week` — Schedule View

**If ~~calendar connected:**
- Fetch events for the requested time range
- Pull attendees, times, descriptions

**If no ~~calendar:**
> "What does your schedule look like? List your meetings or paste your calendar."

**Output:**

```markdown
## Schedule | [Date or Date Range]

### Timeline

| Time | Event | Duration | Attendees |
|------|-------|----------|-----------|
| 9:00 | Team Standup | 15 min | Team (6) |
| 10:00 | — free — | 1 hr | |
| 11:00 | Q2 Planning | 1 hr | Sarah, Mike, Lisa |
| 12:00 | Lunch | 1 hr | |
| 1:00 | — free — | 30 min | |
| 1:30 | Design Review | 45 min | Alex, Jamie |
| 2:15 | — free — | 45 min | |
| 3:00 | 1:1 with Manager | 30 min | Pat |
| 3:30 | — free — | 2.5 hr | |

### Free Blocks
- **10:00–11:00** (1 hr) — Longest morning block
- **1:00–1:30** (30 min)
- **2:15–3:00** (45 min)
- **3:30–6:00** (2.5 hr) — Longest afternoon block

### Meeting Notes
- **Team Standup** — Recurring, 15 min
- **Q2 Planning** — [Description from calendar if available]
- **Design Review** — [Description if available]
- **1:1 with Manager** — [Description if available]
```

### `next-free` — Find Next Available Block

Find the next 30+ minute gap in your schedule:

```markdown
## Next Free Block

**[Time] — [Time]** ([Duration])
[Day, if not today]

That's in [N] minutes / hours from now.
```

### `prep <meeting>` — Meeting Prep

The richest mode. Gathers cross-tool context for a specific meeting.

**Step 1: Identify the meeting**
- Search calendar for the meeting name
- If ambiguous, ask user to clarify

**Step 2: For each attendee, gather context (in parallel)**

**From ~~email (if connected):**
- `gmail_search_messages` with `from:<attendee email>` or `to:<attendee email>` — recent threads
- `gmail_read_message` for the most relevant threads

**From ~~chat (if connected):**
- `slack_search_public_and_private` with `from:<attendee name>` — recent mentions and conversations

**From ~~issue tracker (if connected):**
- Issues related to the meeting topic or assigned to attendees

**Step 3: Generate prep**

```markdown
## Meeting Prep | [Meeting Title]
**[Time, Date]** | [Duration]
**Location:** [If specified]

---

### Attendees

#### [Name] — [Title/Role if known]
- **Recent email:** [Summary of recent email threads with this person]
- **Recent Slack:** [Summary of recent Slack discussions with/about this person]
- **Related issues:** [Any relevant issues they're working on]

#### [Name] — [Title/Role if known]
- **Recent email:** [Summary]
- **Recent Slack:** [Summary]
- **Related issues:** [Issues]

---

### Meeting Context
[From calendar description, related threads, and issue context]

---

### Suggested Topics
1. **[Topic]** — [Why: based on recent email/Slack/issues]
2. **[Topic]** — [Why]
3. **[Topic]** — [Why]

---

### Open Questions
- [Question that came up in email or Slack but wasn't resolved]
- [Question based on related issues]

---

### Your Prep Actions
- [ ] [Quick action to prepare, e.g., "Review the latest design doc shared by Alex"]
- [ ] [Action, e.g., "Check status of blocked issue X"]
```

---

## Graceful Degradation

| Tool Missing | Impact |
|-------------|--------|
| ~~calendar | Cannot fetch events — ask user to describe their schedule |
| ~~email | Skip attendee email context in prep mode |
| ~~chat | Skip attendee Slack context in prep mode |
| ~~issue tracker | Skip related issues in prep mode |

In prep mode, note what's missing:
> "Connect ~~email for recent conversation context with attendees."

---

## Tips

1. **Run `prep` before important meetings** — Even 5 minutes of context makes a difference
2. **Use `next-free` for scheduling** — Quick way to find when you're available
3. **Combine with email triage** — After seeing your schedule, triage emails from today's meeting attendees
4. **This is read-only** — To create or modify events, use your calendar app directly
