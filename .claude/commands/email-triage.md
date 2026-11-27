---
description: Categorize, prioritize, and draft replies for your inbox
argument-hint: "[--unread | --today | --from <sender>]"
---

# /email-triage

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Categorize your inbox into actionable buckets, then draft replies for the items that need them. Drafts are created in ~~email — never auto-sent.

## Usage

```
/email-triage
/email-triage --unread
/email-triage --today
/email-triage --from jane@example.com
```

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                      EMAIL TRIAGE                                │
├─────────────────────────────────────────────────────────────────┤
│  STANDALONE (always works)                                       │
│  ✓ Paste emails or describe your inbox                          │
│  ✓ Get categorized triage view                                   │
│  ✓ Draft replies you can copy/paste                              │
├─────────────────────────────────────────────────────────────────┤
│  SUPERCHARGED (when you connect ~~email)                         │
│  + Fetch emails directly from your inbox                        │
│  + Read full threads for context                                 │
│  + Create drafts directly in ~~email                             │
│  + Extract action items to offer for TASKS.md                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 1: Fetch Emails

**If ~~email connected:**

Build search query based on arguments:
- No args / `--unread`: `gmail_search_messages` with `is:unread`
- `--today`: `gmail_search_messages` with `after:<today's date>`
- `--from <sender>`: `gmail_search_messages` with `from:<sender>`

Read each email with `gmail_read_message`. For emails that are part of a thread, use `gmail_read_thread` to get full conversation context.

**If no ~~email:**
> "Paste the emails you'd like me to triage, or describe your inbox situation."

## Step 2: Categorize

Assign each email to one of 5 categories:

| Symbol | Category | Criteria |
|--------|----------|----------|
| **!** | Respond Now | Time-sensitive, from key contacts, blocking someone, explicit deadline today |
| **>>** | Respond Today | Needs a reply but not urgent, questions directed at you, commitments to follow up |
| **~** | Review | FYI, newsletters, updates — read but no response needed |
| **->** | Delegate | Someone else should handle this, or you need to forward |
| **x** | Archive | Spam, irrelevant, already handled, automated notifications |

## Step 3: Present Triage View

```markdown
## Inbox Triage | [Date]

**[N] emails** — [N] respond now, [N] respond today, [N] review, [N] delegate, [N] archive

### ! Respond Now
| # | From | Subject | Received | Why |
|---|------|---------|----------|-----|
| 1 | [Name] | [Subject] | [Time] | [Brief reason] |
| 2 | [Name] | [Subject] | [Time] | [Brief reason] |

### >> Respond Today
| # | From | Subject | Received | Why |
|---|------|---------|----------|-----|
| 3 | [Name] | [Subject] | [Time] | [Brief reason] |

### ~ Review
| # | From | Subject | Received | Summary |
|---|------|---------|----------|---------|
| 4 | [Name] | [Subject] | [Time] | [One-line summary] |

### -> Delegate
| # | From | Subject | Forward To | Reason |
|---|------|---------|------------|--------|
| 5 | [Name] | [Subject] | [Suggested person] | [Why] |

### x Archive
| # | From | Subject | Reason |
|---|------|---------|--------|
| 6 | [Name] | [Subject] | [Why safe to archive] |
```

## Step 4: Interactive Draft Replies

After presenting the triage view, offer to draft replies:

> "Which items would you like me to draft replies for? Pick by number, or say 'all respond now' / 'all respond today'."

For each selected item:
1. Read the full thread if not already read: `gmail_read_thread`
2. Draft a reply considering the thread context
3. Create the draft in ~~email: `gmail_create_draft`
4. Show the user what was drafted

**Draft guidelines:**
- Be concise but informative
- No markdown formatting in email body — plain text that looks natural
- Match the tone of the conversation
- Include clear next steps or answers
- Never auto-send — always create as draft via `gmail_create_draft`

## Step 5: Extract Action Items

After triage, scan emails for action items:

```markdown
## Action Items from Email

| Source | Action Item | Due |
|--------|------------|-----|
| Email from [Name] | [What needs to be done] | [If mentioned] |
| Thread: [Subject] | [Commitment you made] | [If mentioned] |
```

If `TASKS.md` exists, offer to add:
> "Want me to add these to your task list? (I'll show you exactly what I'll add first.)"

Only write to TASKS.md with explicit user confirmation.

---

## Gmail Tools Used

| Tool | Purpose |
|------|---------|
| `gmail_search_messages` | Fetch emails matching filter criteria |
| `gmail_read_message` | Read individual email content |
| `gmail_read_thread` | Read full conversation thread for context |
| `gmail_create_draft` | Create reply drafts (never auto-send) |

---

## Graceful Degradation

| Tool Missing | Impact |
|-------------|--------|
| ~~email | Cannot fetch emails — ask user to paste or describe inbox |
| TASKS.md | Skip action item extraction to task list |

---

## Tips

1. **Start with `--unread`** — Most common triage use case
2. **Use `--from`** — When you know you need to deal with a specific sender
3. **Draft in batches** — Pick all "Respond Now" items, review drafts, then send from your email client
4. **Run after `/morning-briefing`** — The briefing shows email counts, triage handles the details
