---
description: "Comprehensive task status across parallel agents, background jobs, auto-build, and sprint/Jira — a one-shot 'who's working on what' standup report. Usage: /standup [filter] (e.g. /standup agents, /standup blockers, /standup PROJ-123)"
---

# /standup — Comprehensive Task Status

Produce a single, rich terminal snapshot of **everything in flight right now**: parallel
agents/teammates, background jobs, an autonomous build's phase progress, and the higher-level
sprint/Jira picture. This is the answer to "what is Quinn (and every other agent) actually doing,
and what's blocked?"

`$ARGUMENTS` is an optional filter:
- empty → full report (all four sources)
- `agents` / `teammates` → only the Agent Teams section
- `tasks` / `jobs` → only the background-jobs section
- `build` → only the auto-build section
- `sprint` / `jira` → only the sprint + Jira section
- `blockers` → across ALL sources, show only blocked/failed/stuck items
- a Jira key (e.g. `PROJ-123`) → focus the report on that issue + its linked work

**This is a READ-ONLY command.** It never starts, stops, reassigns, or mutates a task. It only
reports. (Acting on what it surfaces is the user's call.)

---

## How it works

Gather from the four sources **in parallel** (each degrades gracefully — if a source doesn't exist
in this project/session, note it as "— none —" and move on; never error out because a source is
absent). Then render ONE consolidated report.

### Source 1 — Agent Teams task list (primary: "parallel agents working")

1. Call `TaskList`. If it returns "No tasks found", record the section as empty and continue.
2. For every task returned, call `TaskGet` to pull full detail: `subject`, `status`, `owner`,
   `blockedBy`, `blocks`, `description`, and `comments`.
3. Roll the tasks up **by owner** (the teammate, e.g. Quinn) so the user sees per-agent workload,
   then list unowned/available tasks separately.
4. Surface every comment left on a task (the user mentioned "leaving some comment") — comments are
   the running log of a task and are the highest-signal status detail.

> NOTE on background detail: if `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` and a team is active,
> teammates are real Claude sessions and the task list is shared/live. If Agent Teams is OFF, the
> parallel work was likely plain `Agent` subagents, which do **not** populate `TaskList` — say so
> explicitly so the empty list isn't mistaken for "nothing running."

### Source 2 — Background jobs (the `/tasks` pool)

Report the session's background bash + agent tasks: which are **running** vs **completed** vs
**failed**, how long they've been running, and a one-line tail of each running job's latest output.
For a known task ID you may use `TaskOutput` (block=false) to peek at current status/output without
waiting. Do NOT block on, read full transcripts of, or otherwise expand long outputs into the
report — one status line per job.

### Source 3 — auto-build state

If `AUTO_BUILD_STATE.json` exists at the project root, read it and report:
- `build_status`, `build_mode`, `current_phase`, `current_iteration` / `max_iterations`,
  `completion_percentage`
- `phases_completed` (count) and what phase is in flight
- `tests_status` (total / passing / failing)
- `blockers` and `errors_encountered` (these feed the cross-source Blockers roll-up below)
- `agent_teams_enabled` / `team_name` / `active_teammates` (cross-reference with Source 1)

### Source 4 — Sprint + Jira

- If `SPRINT_PLAN.md` exists, parse the task checkboxes: `current_sprint`, counts of
  ✅ completed / 🔄 in-progress / ⬜ pending, and the in-progress task titles.
- If issue keys are present (in `SPRINT_PLAN.md` or `AUTO_BUILD_STATE.json`) **and** the Atlassian
  MCP server is connected, fetch live Jira status for the in-progress/blocked issues via the
  `jira-integration` skill's tools (e.g. `getJiraIssue` / `searchJiraIssuesUsingJql`). If the MCP
  server isn't connected, fall back to the local `SPRINT_PLAN.md` state and add a one-line hint:
  "Jira live status unavailable — run `/mcp` to connect Atlassian." Never block the report on Jira.

---

## Output format (rich terminal summary)

Print exactly one report. Lead with a one-line headline so the user gets the gist before scrolling.

```
🧍 STANDUP — <project name>  ·  <UTC timestamp>
───────────────────────────────────────────────
Headline: 3 agents active · 1 blocked · build 62% (Phase 7/15) · sprint 2 of 4

👥 AGENTS & TEAMMATES        (Agent Teams: ON · team "alpha-build")
  Quinn        🔄 in_progress  T-12  Implement payment webhook handler
                  └ comment: "stuck on Razorpay signature verification, investigating"
  Marcus       🔄 in_progress  T-15  Wire /orders endpoints
  Sofia        ✅ completed     T-09  Orders list page
  (unassigned) ⬜ pending        T-18  Admin refund screen   [blockedBy: T-12]

⚙️  BACKGROUND JOBS
  ▶ running    bash#a1b2   pytest -q          (4m12s)  … 142 passed, 1 failing
  ✓ done       agent#c3d4  security-auditor   (exit 0)

🏗️  AUTO-BUILD
  status in_progress · mode agent_teams · Phase 7 (APIs) · iter 18/100 · 62%
  tests 142/143 passing · phases_completed 9/15

📋 SPRINT & JIRA
  Sprint 2/4 · 14 ✅ / 3 🔄 / 9 ⬜
  PROJ-123  In Progress  Payment webhooks   (Quinn)
  PROJ-130  Blocked      Admin refunds      ← waiting on PROJ-123

🚧 BLOCKERS  (across all sources)
  • T-18 / PROJ-130 blocked by T-12 (payment webhook) — Quinn investigating signature verify
  • 1 failing test: test_webhook_signature

➡️  WHAT'S NEXT
  • Unblock T-12 (Quinn) → unblocks T-18 + PROJ-130
  • Fix failing signature test
```

Adapt the sections to what actually exists — **omit a whole section** (don't print an empty box) if
its source returned nothing, except always print the headline. When `$ARGUMENTS` narrows the scope,
print only the requested section (or, for `blockers`, only the cross-source Blockers roll-up).

### Rules

- **Read-only. Always.** Never call `TaskUpdate`, `TaskStop`, transition a Jira issue, or edit any
  state file. If the user wants to act, point them at the relevant command (`/resume-build`,
  `/feature`, `/ship`) — don't do it inside `/standup`.
- **Never block the whole report on one slow/absent source.** Gather in parallel; a missing source
  is "— none —", not an error.
- **Comments and blockers are the headline signal** — always surface task comments and always
  compute the cross-source Blockers roll-up (it's the thing the user opens this command to see).
- **One line per item.** Don't expand full task descriptions, full job output, or full Jira bodies
  into the report — this is a scannable standup, not a dump.
- Timestamp the report in UTC so snapshots are comparable across runs.
