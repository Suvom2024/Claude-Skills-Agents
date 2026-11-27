---
description: Find the work email for a named person at a named company. Use when the user asks for "the email of X at Y", "how do I email X", or "get a work email for X".
---

# Find Work Email

Resolve a person identified by name + company to a verified work email address.

## Inputs

The user provides a name and a company. Examples:

- "Get the work email for Jane Doe at Stripe"
- "I need to email John Smith at notion.com"

Parse `$ARGUMENTS` (if present) into:

- **name** — full name preferred, partial accepted.
- **company** — name or domain.

If either is missing, ask once before proceeding.

## Procedure

1. Call `enrich_person_lookup` with `name` and `company_name` to resolve the person to a profile URL.
2. If the profile URL is found, call `enrich_work_email` on that URL.
3. If `enrich_person_lookup` returns no match, fall back to `enrich_role_lookup` if the user mentioned a role, otherwise to `enrich_employee_search` with the name as the keyword.

## Output

Return:

- Full name (verbatim from profile)
- Current title and company (verbatim — confirms it's the right person)
- Profile URL
- Work email
- Confidence note if any (e.g. "matched on partial name")

If the email comes back empty or low-confidence, say so explicitly. Do not invent emails. Suggest `/enrichlayer:research-account` if the user wants to find someone else at the same company.

## Privacy reminder

If the user is doing outreach, briefly note that work emails should be used in compliance with applicable email regulations (GDPR, CAN-SPAM). Don't lecture — one short line, only on the first email lookup of the conversation.
