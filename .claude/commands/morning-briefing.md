---
description: Aggregated morning view — email, Slack, calendar, issues, and tasks prioritized into one briefing
argument-hint: "[--quick | --full]"
---

# /morning-briefing

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Start your day with a prioritized view across all your tools. Works standalone when you describe your day, supercharged when you connect your email, chat, calendar, and issue tracker.

## Usage

```
/morning-briefing
/morning-briefing --quick
/morning-briefing --full
```

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                    MORNING BRIEFING                              │
├─────────────────────────────────────────────────────────────────┤
│  STANDALONE (always works)                                       │
│  ✓ You describe: today's meetings, priorities, pending items    │
│  ✓ I organize: prioritized action plan for your day             │
│  ✓ Output: scannable 2-minute briefing across all tools         │
├─────────────────────────────────────────────────────────────────┤
│  SUPERCHARGED (when you connect your tools)                      │
│  + Email: unread count, urgent messages, needs-reply             │
│  + Chat: mentions, DMs waiting for you                           │
│  + Calendar: today's meetings with attendees and context         │
│  + Issue tracker: assigned issues, due today, blocked            │
│  + TASKS.md: open tasks from productivity plugin                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 1: Gather Context (in parallel)

Fetch from all available sources simultaneously:

**~~email (if connected):**
- Search for unread emails: `gmail_search_messages` with `is:unread`
- Search for urgent/flagged: `gmail_search_messages` with `is:important is:unread`
- Read top priority messages: `gmail_read_message` for each urgent item

**~~chat (if connected):**
- Get user profile: `slack_read_user_profile` (no user_id)
- Search for mentions: `slack_search_public_and_private` with `to:me after:<yesterday>`

**~~calendar (if connected):**
- Get today's events with attendees, times, and descriptions

**~~issue tracker (if connected):**
- Fetch issues assigned to user that are open/in-progress
- Filter for: due today, blocked, or recently updated

**If no connectors available:**
> "What's on your plate today? Meetings, emails you need to respond to, tasks, anything urgent?"

Work with whatever the user provides.

## Step 2: Read TASKS.md (if present)

Check for `TASKS.md` in the current working directory. If it exists:
- Read Active and Waiting On sections
- Note overdue or urgent tasks
- **Read only** — never modify without user confirmation

If it doesn't exist, skip this section.

## Step 3: Prioritize Across Sources

```
Priority ranking:
1. URGENT: Meetings starting within 60 minutes
2. URGENT: Emails flagged important/urgent from key contacts
3. HIGH: Slack DMs waiting for your reply
4. HIGH: Issues due today or blocked
5. MEDIUM: Unread emails needing response
6. MEDIUM: Slack mentions needing response
7. LOW: Issues due this week
8. LOW: FYI emails and informational Slack mentions
```

Select the #1 Priority:
- If meeting in <60min → prep that meeting
- If urgent email from key contact → respond first
- If blocked issue → unblock it
- Else → highest-impact item from any source

## Step 4: Generate Briefing

```markdown
# Morning Briefing | [Day, Month Date]

---

## Priority Action

**[Most important thing to do right now]**
[Why it matters and what to do about it]

---

## At a Glance

| Unread Emails | Slack Mentions | Meetings Today | Issues Due | Open Tasks |
|---------------|---------------|----------------|------------|------------|
| [N] | [N] | [N] | [N] | [N] |

---

## Today's Schedule

### [Time] — [Meeting Title]
**Attendees:** [Names]
**Context:** [One-line: what this meeting is about, what's at stake]
**Prep:** [Quick action before this meeting]

### [Time] — [Meeting Title]
**Attendees:** [Names]
**Context:** [One-line context]
**Prep:** [Quick action]

*Run `/calendar prep [meeting]` for detailed meeting prep*

---

## Needs Your Response

### Email
| Priority | From | Subject | Received |
|----------|------|---------|----------|
| ! | [Name] | [Subject] | [Time] |
| >> | [Name] | [Subject] | [Time] |

### Slack
| Priority | From | Channel/DM | Summary |
|----------|------|------------|---------|
| ! | [Name] | [Channel] | [One-line] |
| >> | [Name] | DM | [One-line] |

---

## Issues & Tasks

### Due Today
| Source | Title | Status |
|--------|-------|--------|
| [Linear/Jira] | [Issue title] | [Status] |
| TASKS.md | [Task title] | Active |

### Blocked
| Source | Title | Blocked By |
|--------|-------|------------|
| [Tracker] | [Issue] | [Reason] |

---

## Suggested Morning Sequence

1. **[Action]** — [Why now] (~[X] min)
2. **[Action]** — [Why now] (~[X] min)
3. **[Action]** — [Why now] (~[X] min)
```

Assemble sections based on available data:
1. Priority Action — Always include
2. At a Glance — Include counters for connected tools only
3. Today's Schedule — From calendar or user input
4. Needs Your Response — From email and/or chat
5. Issues & Tasks — From issue tracker and/or TASKS.md
6. Suggested Morning Sequence — Always include top 3 actions

**Skip sections for unconnected tools.** Note what's missing at the bottom:
> "Connect ~~email for inbox priorities. Connect ~~chat for Slack mentions."

## Step 5: Suggest Next Commands

After presenting the briefing, suggest natural follow-ups:

```
**Next steps:**
- `/email-triage` — Categorize and respond to your inbox
- `/slack-catchup` — Catch up on mentions and DMs
- `/calendar prep [meeting name]` — Prep for your first meeting
```

---

## Quick Mode (`--quick`)

Abbreviated 4-line briefing:

```markdown
# Quick Brief | [Date]

**#1:** [Priority action]
**Schedule:** [N] meetings — [Meeting 1], [Meeting 2], [Meeting 3]
**Needs response:** [N] emails, [N] Slack mentions
**Due today:** [N] issues, [N] tasks
```

---

## Graceful Degradation

When tools are not connected, skip their sections and note what's missing:

| Tool Missing | Impact |
|-------------|--------|
| ~~email | Skip email counts, Needs Your Response (email), email priorities |
| ~~chat | Skip Slack counts, Needs Your Response (Slack), mention summaries |
| ~~calendar | Skip Today's Schedule, ask user about meetings |
| ~~issue tracker | Skip Issues section, rely on TASKS.md only |
| TASKS.md | Skip task counts, note productivity plugin not set up |

---

## Tips

1. **Run this first thing** — It's designed to be the first command of your day
2. **Use `--quick`** — When you just need the headlines, not the full report
3. **Follow the sequence** — The suggested morning sequence is ordered by priority and timing
4. **Connect more tools** — Each connected tool makes the briefing richer
