---
description: Recap accomplishments, identify loose ends, and prep tomorrow's priorities
argument-hint: "[--quick]"
---

# /end-of-day

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Wrap up your day with a clear picture of what you accomplished, what's still open, and what to focus on tomorrow.

## Usage

```
/end-of-day
/end-of-day --quick
```

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                     END OF DAY REVIEW                            │
├─────────────────────────────────────────────────────────────────┤
│  STANDALONE (always works)                                       │
│  ✓ You describe: what you did today, what's still open          │
│  ✓ I organize: accomplishments, loose ends, tomorrow's plan     │
│  ✓ Offer to draft follow-ups                                     │
├─────────────────────────────────────────────────────────────────┤
│  SUPERCHARGED (when you connect your tools)                      │
│  + Email: sent messages, unanswered emails, unsent drafts       │
│  + Chat: messages sent, unresolved threads                       │
│  + Calendar: meetings attended, follow-ups needed                │
│  + Issue tracker: issues updated, still open                     │
│  + TASKS.md: completed vs. still open                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 1: Gather Today's Activity

**If connectors available, fetch in parallel:**

**~~email (if connected):**
- Sent emails: `gmail_search_messages` with `from:me after:<today's date>`
- Unanswered emails: `gmail_search_messages` with `is:unread` (still in inbox)
- Unsent drafts: `gmail_list_drafts`

**~~chat (if connected):**
- Messages you sent: `slack_search_public_and_private` with `from:me after:<today's date>`
- Unresolved threads: mentions from today without your reply

**~~calendar (if connected):**
- Today's meetings that already occurred

**~~issue tracker (if connected):**
- Issues you updated today
- Issues still assigned and open

**If no connectors:**
> "How was your day? What did you work on? Anything still hanging?"

## Step 2: Check TASKS.md

If `TASKS.md` exists:
- Read Active and Waiting On sections
- Compare against today's activity to identify what was accomplished
- Note tasks still open
- **Read only** — never modify without user confirmation

## Step 3: Generate Review

```markdown
# End of Day | [Day, Month Date]

---

## Accomplished Today

- [What you did — meetings, emails sent, issues resolved, tasks completed]
- [Each item with brief context]
- [Pulled from email sent, Slack activity, issue tracker updates, TASKS.md completions]

---

## Loose Ends

### Unanswered Emails
| From | Subject | Received | Priority |
|------|---------|----------|----------|
| [Name] | [Subject] | [Time] | [!/>>] |

### Unresolved Slack Threads
| Channel | Topic | From | Status |
|---------|-------|------|--------|
| #[channel] | [Topic] | [Name] | Awaiting your reply |

### Unsent Drafts
| To | Subject | Created |
|----|---------|---------|
| [Name] | [Subject] | [Time] |

### Open Issues
| Source | Title | Status | Due |
|--------|-------|--------|-----|
| [Tracker] | [Issue] | [Status] | [Date] |

### Open Tasks (from TASKS.md)
| Task | Section | Note |
|------|---------|------|
| [Task] | Active | [Context if any] |

---

## Follow-Up Drafts

For each meeting today, offer to draft follow-up:

> "You had [N] meetings today. Want me to draft follow-up emails or messages for any of them?"

If yes, draft via `gmail_create_draft` or `slack_send_message_draft` (never auto-send).

---

## Tomorrow's Priorities

Based on today's loose ends and upcoming schedule:

1. **[Priority]** — [Why: carried over from today / meeting prep / deadline]
2. **[Priority]** — [Why]
3. **[Priority]** — [Why]

---

## Day Stats

| Emails Sent | Slack Messages | Meetings | Issues Updated | Tasks Completed |
|-------------|---------------|----------|----------------|-----------------|
| [N] | [N] | [N] | [N] | [N] |
```

Assemble sections based on available data:
1. Accomplished Today — Always include
2. Loose Ends — Include subsections for connected tools only
3. Follow-Up Drafts — If calendar connected and meetings occurred
4. Tomorrow's Priorities — Always include
5. Day Stats — Counters for connected tools only

## Step 4: Offer Follow-Up Drafts

For each meeting attended today:
1. List the meeting with attendees
2. Offer to draft follow-up email or Slack message
3. If user accepts, draft via `gmail_create_draft` or `slack_send_message_draft`
4. Never auto-send

## Step 5: Quick Mode (`--quick`)

Abbreviated 4-line end-of-day:

```markdown
# EOD | [Date]

**Done:** [2-3 key accomplishments]
**Loose ends:** [N] unanswered emails, [N] unresolved Slack threads, [N] open issues
**Tomorrow:** [Top priority for tomorrow]
**Unread:** [N] emails, [N] Slack mentions
```

---

## Cross-Reference with Morning Briefing

If `/morning-briefing` ran earlier in the same session, compare:

```markdown
## Morning Plan vs. Reality

| Morning Priority | Status |
|-----------------|--------|
| [Priority from morning] | Done / Partially done / Not started |
| [Priority from morning] | Done / Carried to tomorrow |
```

---

## Graceful Degradation

| Tool Missing | Impact |
|-------------|--------|
| ~~email | Skip sent emails, unanswered emails, unsent drafts sections |
| ~~chat | Skip Slack activity and unresolved threads |
| ~~calendar | Skip meetings attended and follow-up drafts |
| ~~issue tracker | Skip issues updated section |
| TASKS.md | Skip task completion tracking |

---

## Tips

1. **Run this at the end of every day** — Even 2 minutes of reflection helps you start tomorrow faster
2. **Use `--quick`** — When you just need a snapshot, not the full review
3. **Draft follow-ups now** — Easier to write while the meeting is fresh; send tomorrow morning
4. **Compare with morning briefing** — See if your day matched your plan
