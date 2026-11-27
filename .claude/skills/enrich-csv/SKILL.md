---
description: Batch-enrich a CSV of names+companies into a richer CSV with profile URLs, titles, and optionally work emails. Use when the user provides a CSV path and asks to "enrich", "look up everyone in this list", or "find emails for these contacts".
---

# Enrich CSV

Batch-enrich a CSV of contacts using the Enrich Layer API. Adds profile URLs, current titles, and (on request) work emails.

## Inputs

- A path to a CSV file (absolute path, or relative to the current working directory).
- Optional flags from `$ARGUMENTS`:
  - `--with-emails` — also resolve work emails (much more expensive)
  - `--limit N` — only process the first N rows
  - `--name-col=<col>`, `--company-col=<col>` — override the column auto-detection

## Procedure

1. **Read the CSV** with the Read tool. Detect the columns: look for headers matching `name|full_name|first.*last|contact`, and `company|account|organization|employer`. If the auto-detection is ambiguous, ask the user once which columns to use.

2. **Estimate cost** before running. Each row consumes:
   - 1 credit for `enrich_person_lookup`
   - +N credits for `enrich_work_email` if `--with-emails` is set
   Show the user the estimate and ask for confirmation if the estimate exceeds 50 credits OR the row count exceeds 25, unless the user has already pre-approved (e.g., said "go ahead").

3. **Process rows sequentially.** For each row:
   - Call `enrich_person_lookup` with `name` and `company_name` from the row.
   - If a profile URL is returned, capture: profile_url, current_title, current_company, location.
   - If `--with-emails` is set and a profile URL was found, call `enrich_work_email` and capture the email.
   - Handle empty results gracefully — record `null` and a short reason.

4. **Write the output CSV** alongside the input with a `.enriched.csv` suffix. Preserve all original columns, append: `profile_url`, `current_title`, `current_company`, `location`, and (if requested) `work_email`, `email_status`.

5. **Report a summary** at the end:
   - Rows processed / hit rate / credits consumed
   - Path to the output file
   - List of rows that didn't resolve (so the user can investigate)

## Behavior rules

- Never rewrite the input file. Always write a new file with the `.enriched.csv` suffix.
- Rate-limit by yielding the model loop between rows — don't blast 1000 calls back-to-back.
- If the user says "stop" partway through, save what's been processed so far before exiting.
- If a row's name field looks malformed (e.g. only an email, only a company), skip it and note in the summary.
