---
allowed-tools: Bash, Read, Write, Glob, Grep, AskUserQuestion
argument-hint: [project-name]
description: Switch to a different project mid-session. Drains the current project context and loads the target project's memory.
---

# Switch Project

## Step 1 — Parse argument

If `$ARGUMENTS` is provided, fuzzy-match it against known project names:

1. Read all `~/.claude/project-sessions/*/project.json` files. Extract `project_basename` from each.
2. Compare `$ARGUMENTS` against each `project_basename` case-insensitively (prefix match is sufficient).
3. If exactly one match, use it as the target project.
4. If multiple matches, call `AskUserQuestion` listing the matching projects (show `project_basename`, `last_active`, `total_msgs` from each `project.json`). Use the user's pick as the target.
5. If no match, call `AskUserQuestion` listing ALL projects. Use the user's pick as the target.

## Step 2 — No argument

If `$ARGUMENTS` is empty or not provided:

1. Read all `~/.claude/project-sessions/*/project.json` entries.
2. If zero entries exist, respond exactly: `No projects found. Run \`/normalize-sessions --migrate\` to import existing sessions.` and STOP.
3. Otherwise, call `AskUserQuestion` listing each project with `project_basename`, `last_active`, and `total_msgs`. Use the user's pick as the target.

## Step 3 — Same-project guard

If the target project's slug matches the `[PROJECT OFFER]` slug from the SessionStart context (or was the last `/switch-project` target in this session), respond exactly: `Already in \`<basename>\`.` and STOP.

## Step 4 — Drain outgoing

This is where the heavy work happens — on the outgoing side, not on load.

1. Derive the current session's cwd slug: take the current working directory path and replace all `/` with `-`.
2. Find the most recently modified `.jsonl` file in `~/.claude/projects/<cwd-slug>/`.
3. Invoke via Bash:
   ```
   bash ~/.claude/plugins/marketplaces/session-normalizer-local/hooks/run-hook.cmd segment-normalize --jsonl <path-to-jsonl>
   ```
   This drains the current session's turns into the outgoing project's `history.jsonl` AND recomposes its `briefs/latest.md`.
4. If the drain fails, warn the user but continue: "Warning: drain of outgoing project failed — outgoing memory may be one session behind."

## Step 5 — Load incoming

1. Read `~/.claude/project-sessions/<target-slug>/briefs/latest.md`.
2. If the file exists and is non-empty:
   - Output the contents of `briefs/latest.md` **verbatim** as your next message. No preamble. No summary. Your response IS the brief.
   - Then follow with exactly one sentence: `Switched to \`<basename>\`. What's next?`
3. If `briefs/latest.md` does not exist or is empty:
   - Invoke `/compose-brief <target-slug>` as a fallback to generate and emit the brief.
   - Then follow with exactly one sentence: `Switched to \`<basename>\`. What's next?`

## Step 6 — Context boundary

After loading, treat everything before this point as the previous project's context. Everything after is the new project's continuation. The user's next message is turn N+1 of the target project.

## Reminders

- Source of truth is `~/.claude/plugins/marketplaces/session-normalizer-local/`. Never read or edit under `cache/`.
- `<target-slug>` is the directory name under `~/.claude/project-sessions/`, not a filesystem path.
- If anything in the drain step fails, warn but do not abort — loading the incoming project is more important than a clean drain.
