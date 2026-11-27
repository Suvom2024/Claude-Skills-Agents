---
description: Build a sales/recruiting research brief on a target company — profile, headcount, top employees, recent hiring signals. Use when the user asks to "research", "look up", "tell me about", "build a brief on", or "give me an account summary for" a named company.
---

# Research Account

Compile a structured research brief on a target company for sales, recruiting, or competitive analysis.

## Inputs

The user provides a company name, domain, or professional network URL. Examples:

- "Research Notion"
- "Build me an account brief on stripe.com"
- "Tell me about Vercel — who works there, what's their hiring like?"

If `$ARGUMENTS` is provided, parse the company identifier from it. If only a name is given, accept it — the underlying tools resolve names to URLs.

## Procedure

Run these tools in order. If a step fails, note the gap and continue:

1. `enrich_company_profile` (or `enrich_company_lookup` first if you only have a name) — get the structured company profile: industry, size band, headquarters, founded date, description, specialities.
2. `enrich_employee_count` — exact current headcount.
3. `enrich_employee_list` (limit ~5) — sample of current employees, biased toward senior titles when supported.
4. `enrich_job_search` with the company as filter — recent open roles. This is a hiring signal; absence is also informative.
5. (Optional) `enrich_company_search` with similar industry/size filters to surface 2-3 lookalike companies, only if the user explicitly asks for "similar companies" or "competitors".

## Output format

Produce a structured brief with these sections, omitting any section where data was unavailable:

```
## <Company Name>

<one-paragraph description from profile, lightly edited>

- Industry: <industry>
- Size: <size band> (~<exact headcount> employees)
- HQ: <city, country>
- Founded: <year>
- Website: <URL>
- Profile: <professional network URL>

### Notable people
- <Name>, <Title> — <profile URL>
- <Name>, <Title> — <profile URL>
... (up to 5)

### Hiring signal
<N> open roles. Most recent: <list 3 with titles + locations>.

### Lookalikes (if requested)
- <Company> — <one-line why>
```

## Behavior rules

- Do NOT call `enrich_work_email` here — this skill produces a brief, not contact info. If the user wants emails, point them at `/enrichlayer:find-decision-maker` or `/enrichlayer:find-work-email`.
- Respect credit cost — this skill calls 4-5 endpoints. If the user already asked for "just the basics", skip the employee list and job search.
- Cite URLs verbatim. Never invent employee names.
