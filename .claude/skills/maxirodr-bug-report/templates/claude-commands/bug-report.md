---
description: Fetch and analyze production errors from the /api/errors endpoint
allowed-tools: Read, Bash, Glob, Grep
---

# Bug Report — Fetch & Analyze Production Errors

## Instructions

1. **Read environment variables** from the project's `.env` file:
   - `ERRORS_API_URL` — the full URL to the /api/errors endpoint (e.g., `https://example.com/api/errors`)
   - `ERRORS_TOKEN` — the bearer token for authentication

   If either is missing, tell the user to set them in `.env` and stop.

2. **Parse arguments** from the user's command (if provided):
   - `date:YYYY-MM-DD` — specific date to fetch (default: today)
   - `search:keyword` — filter errors by keyword

3. **Fetch errors** using curl:
   ```bash
   curl -s "${ERRORS_API_URL}?date=${DATE}&search=${SEARCH}" \
     -H "Authorization: Bearer ${ERRORS_TOKEN}"
   ```

4. **Handle error responses**:
   - `401 Unauthorized` — token is wrong. Tell the user to check ERRORS_TOKEN.
   - `403 Banned` — IP is banned (too many failed attempts). Tell the user to wait 24h or clear the ban on the server.
   - `404` — no logs for that date. Show the `available_dates` from the response so the user can pick a valid date.

5. **If errors are found**, process them:
   - Parse the JSON response
   - Group duplicate errors (same message + same action)
   - For each unique error:
     a. Show: timestamp, level, message, action, URL, exception_class
     b. If `file` field exists (e.g., `app/Services/Foo.php:42`), search for that file in the local codebase
     c. Read the relevant code around that line
     d. Analyze the root cause
     e. Propose a specific fix with code

6. **Show summary table**:

   | # | Severity | Error | Count | File | Proposed Fix |
   |---|----------|-------|-------|------|--------------|
   | 1 | ERROR    | ...   | 3     | ...  | ...          |
   | 2 | WARNING  | ...   | 12    | ...  | ...          |

7. **Ask the user**: "Do you want me to apply the proposed fixes?"

   If yes, implement the fixes one by one, showing the diff for each change.
