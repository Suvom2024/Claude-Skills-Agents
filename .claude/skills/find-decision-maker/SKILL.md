---
description: Find a decision maker at a company by role (CTO, VP Sales, etc.) and return their name, profile URL, and work email. Use when the user asks to find a specific role-holder at a named company, the buyer/decision-maker for an account, or "who is the X at Y".
---

# Find Decision Maker

Find the person holding a specific role at a company, then resolve their work email.

## Inputs

The user will provide a role and a company. Common phrasings:

- "Find the CTO of Notion"
- "Who is the VP of Sales at Stripe?"
- "Get the work email for the Head of Engineering at Vercel"

If the user invokes this skill with arguments, treat `$ARGUMENTS` as a free-form description of the target. Parse out:

- **role** — the job title or function (e.g. "CTO", "VP Sales", "Head of Marketing"). Map common abbreviations to canonical role keywords.
- **company** — the company name or domain.

If either is missing, ask one clarifying question before calling tools.

## Procedure

1. Call `enrich_role_lookup` with `company_name` and `role` to find the person currently in that role. This returns the person's profile URL and basic identity.
2. If the role lookup returns a profile URL, call `enrich_work_email` on that URL to retrieve the verified work email. This step costs additional credits — only run it if the user asked for an email.
3. If the role lookup returns no match, fall back to `enrich_employee_search` with the role keyword as the search term to surface likely candidates, then ask the user which one to follow up on.

## Output format

Report back with:

- Full name
- Current title (verbatim from the profile)
- Profile URL
- Work email (if requested and available)
- A one-line note if confidence is low (e.g. role lookup matched on a partial title)

Do not fabricate. If a field is unavailable, say so explicitly. Always cite the profile URL so the user can verify.

## Credit awareness

- `enrich_role_lookup` and `enrich_work_email` each consume credits. Mention the rough cost only if the user asks.
- If the user asks for "everyone in the C-suite" or similar, do NOT loop this skill — use `/enrichlayer:research-account` instead.
