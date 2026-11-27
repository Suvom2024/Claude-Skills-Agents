---
description: Catch up on what you missed in Slack — mentions, DMs, and channel summaries
argument-hint: "[#channel1, #channel2 | --mentions | --dms]"
---

# /slack-catchup

> If you see unfamiliar placeholders or need to check which tools are connected, see [CONNECTORS.md](../CONNECTORS.md).

Catch up on what YOU missed in Slack. This is user-centric catch-up — what needs your attention — not channel-centric summaries. For channel summaries and digests, use the Slack plugin's `/slack:summarize-channel` and `/slack:channel-digest` commands.

## Usage

```
/slack-catchup
/slack-catchup --mentions
/slack-catchup --dms
/slack-catchup #design, #engineering
```

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                     SLACK CATCH-UP                                │
├─────────────────────────────────────────────────────────────────┤
│  STANDALONE (always works)                                       │
│  ✓ You describe: what channels, what you missed                 │
│  ✓ I organize: what needs your attention vs. FYI                │
│  ✓ Draft responses you approve before sending                    │
├─────────────────────────────────────────────────────────────────┤
│  SUPERCHARGED (when you connect ~~chat)                          │
│  + Auto-find your mentions and DMs                              │
│  + Categorize by urgency                                         │
│  + Summarize channels you care about                             │
│  + Draft replies in Slack mrkdwn format                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 1: Get User Context

**If ~~chat connected:**

1. Get current user profile: `slack_read_user_profile` (no user_id) — to get your user ID and display name
2. Search for mentions: `slack_search_public_and_private` with `to:me after:<yesterday>` or `<@USER_ID> after:<yesterday>`
3. For threaded mentions, read full thread context: `slack_read_thread`

**If no ~~chat:**
> "Which Slack channels or conversations do you want to catch up on? Or paste messages you need help with."

## Step 2: Categorize Mentions

Sort every mention into one of 3 buckets:

| Category | Criteria |
|----------|----------|
| **Needs response** | Direct question to you, request for input, action item assigned to you, explicit ask |
| **FYI** | You were tagged for awareness, group mention, announcement with your team tagged |
| **Resolved** | Question that was already answered by someone else, thread that concluded |

```markdown
## Your Slack Mentions | [Date]

### Needs Response ([N])
| Channel | From | Summary | Thread? |
|---------|------|---------|---------|
| #[channel] | [Name] | [One-line summary of what they need] | [Yes/No] |
| DM | [Name] | [One-line summary] | — |

### FYI ([N])
| Channel | From | Summary |
|---------|------|---------|
| #[channel] | [Name] | [What you should know] |

### Resolved ([N])
| Channel | Topic | Resolution |
|---------|-------|------------|
| #[channel] | [What was asked] | [How it was resolved] |
```

## Step 3: Gather DMs

**If ~~chat connected:**
- Search for DMs waiting for your reply: messages in DMs where the other person sent the last message
- `slack_search_public_and_private` with `in:<@USER_ID>` for recent DM activity

```markdown
### DMs Waiting for You
| From | Last Message | Summary |
|------|-------------|---------|
| [Name] | [Time] | [What they said / what they need] |
```

## Step 4: Summarize Specified Channels

If the user provided channel names, or if no specific arguments given, summarize the user's top channels:

For each channel:
1. Use `slack_search_channels` to find the channel ID
2. Use `slack_read_channel` to get recent messages
3. For threaded messages, use `slack_read_thread` for context

Produce 3-5 bullet summaries per channel:

```markdown
## Channel Summaries

### #[channel-name]
- **[Decision]:** [What was decided and by whom]
- **[Question]:** [Open question, who asked, any answers so far]
- **[Announcement]:** [What was announced]
- **[Discussion]:** [Summary of active discussion]

### #[channel-name]
- **[Topic]:** [Summary]
- **[Topic]:** [Summary]
```

Focus on: decisions made, questions asked, announcements, and active discussions. Skip casual chatter.

## Step 5: Interactive Draft Responses

Offer to draft responses for items in "Needs Response":

> "Want me to draft replies for any of these? Pick by number."

For each selected item:
1. Read the full thread if not already: `slack_read_thread`
2. Draft a reply using **Slack mrkdwn format**:
   - `*bold*` (single asterisks, NOT double)
   - `_italic_` (underscores)
   - `<url|text>` for links
   - No `## headers` — use `*bold text*` on its own line instead
   - No `---` horizontal rules
3. Send as draft: `slack_send_message_draft` — **never auto-send**
4. Show the user what was drafted

---

## Differentiation from Slack Plugin

| This plugin (`/slack-catchup`) | Slack plugin (`/slack:summarize-channel`, `/slack:channel-digest`) |
|-------------------------------|----------------------------------------------------------------------|
| **User-centric:** What needs YOUR attention | **Channel-centric:** What happened in a channel |
| Finds your mentions, DMs, and action items | Summarizes all channel activity |
| Categorizes by urgency to you | Organizes by topic/theme |
| Cross-references with email and tasks | Slack-only context |

---

## Graceful Degradation

| Tool Missing | Impact |
|-------------|--------|
| ~~chat | Cannot search Slack — ask user to describe what they missed |
| ~~email | No cross-referencing with email (standalone Slack catch-up still works) |

---

## Tips

1. **Use `--mentions` first thing** — See just what's directed at you
2. **Use `--dms` before meetings** — Clear your DM queue
3. **Specify channels** — When you know which channels had activity while you were away
4. **Run after `/morning-briefing`** — The briefing shows mention counts, this handles the details
