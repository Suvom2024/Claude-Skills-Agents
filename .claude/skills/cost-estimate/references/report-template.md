# Report Template

Format the final output as a clean terminal-style report inside a code block:

```
PROJECT COST ESTIMATE -- {project name}
Scanned: {date} | {total_files} files | {total_loc} LOC | {languages}
{if GitHub: Source: github.com/{owner}/{repo} | Stars: {n} | Forks: {n} | Contributors: {n}}
{if GitHub: Created: {date} | Last push: {date} | Age: {n months/years}}

--- CODEBASE ANALYSIS ---

{if GitHub repo metadata available:}
GitHub Stats:     {stars} stars, {forks} forks, {contributors} contributors
GitHub Languages: {language breakdown from API with percentages}
Repository Size:  {size} KB | License: {license}
{end if}

Languages:        {breakdown from local scan}
Dependencies:     {count} packages
API Integrations: {list of detected services}
Infrastructure:   {Vercel/Railway/Supabase/etc}
Complexity Score: {avg}/5

--- ESTIMATED HUMAN EFFORT ---

Base hours:    {hours} (at {rate} LOC/hr avg)
With overhead: {hours * 1.75} hours (planning, review, QA, devops, iteration)

--- COST BREAKDOWN ---

| Scenario              | Calendar Time | Human Hours | Total Cost (USD) |
|-----------------------|---------------|-------------|------------------|
| Solo Dev (US)         | ~{months} mo  | {hours}     | ${cost}          |
| Lean Startup (US)     | ~{months} mo  | {hours}     | ${cost}          |
| Growth Company (US)   | ~{months} mo  | {hours}     | ${cost}          |
| Enterprise (US)       | ~{years} yr   | {hours}     | ${cost}          |
| Polish Software House | ~{months} mo  | {hours}     | ${cost}          |
| Polish Internal Team  | ~{months} mo  | {hours}     | ${cost} ({PLN})  |

--- POLISH MARKET CONTEXT (2026) ---

If built by a Polish software house for a US/EU client:
- Blended rate: ~$55/hr (vs US $125/hr -- 2.3x cheaper)
- Same quality tier as Western Europe, EU timezone overlap
- Monthly team burn: ~{PLN}/mo for {team_size} devs
- Poland: 400,000+ developers, 1,050+ software houses (Clutch)
- #1 IT outsourcing destination in CEE

What Polish devs actually earn (B2B net/month):
- Senior: 25,000 PLN (~$6,250)    | US equivalent: $17,500/mo
- Mid:    17,000 PLN (~$4,250)    | US equivalent: $11,900/mo
- Junior: 10,000 PLN (~$2,500)    | US equivalent: $7,900/mo
- US costs 2.8-3.2x more for equivalent seniority

Highest-paid Polish specializations (B2B net/mo):
- Architecture: 25,200-32,500 PLN    - DevOps: 21,000-28,100 PLN
- Security: 20,600-26,900 PLN        - Data/BI: 21,000-26,900 PLN

Market trends (2025-2026):
- 44% increase in IT job postings YoY (No Fluff Jobs)
- 70.1% of IT workers got raises in past 12 months
- AI/ML specialists: +15% salary growth on B2B
- Go language salaries: +35.7% YoY
- Average annual salary growth: 5-7% (stabilizing)
- B2B dominant in IT. B2B net runs 50-100% above UoP net.

Polish reality check:
- A solo Polish senior dev (B2B) costs ~25K PLN/mo ($6,300)
- For {human_hours} hours of work, that's ~{months} months = ~{cost_pln} PLN
- Same work in US: {cost_usd_solo} -- Poland saves ~{savings_pct}%
- Typical Polish software house quote for this project: ${house_quote}
  (they'd pad timeline 2-3x for safety margin and account management)
- 3-person Polish team (sr+mid+jr): $156K/yr vs $448K in US (saves $292K)
- 5-person Polish team via SW house: $530K/yr vs $1.16M in US (saves $631K)

--- VALUE PER CLAUDE HOUR ---

| Metric                    | Value                    |
|---------------------------|--------------------------|
| Engineering value (avg)   | ${value}                 |
| Full team value (growth)  | ${value}                 |
| Claude active hours       | {hours}                  |
| $/Claude hour             | ${value}/hr              |
| Speed multiplier          | {multiplier}x faster     |
| Claude cost (Pro sub)     | ~${cost}                 |
| Net savings vs Solo (US)  | ${savings}               |
| Net savings vs Polish SH  | ${savings}               |
| ROI                       | {roi}x                   |

--- THE HEADLINE ---

Claude worked for approximately {hours} hours across {days} calendar days
and produced the equivalent of ${solo_cost} in professional engineering value
-- roughly ${per_hour} per Claude hour.

A US growth-stage company would spend ${growth_cost} and {months} months.
A Polish software house would quote ${polish_cost} and {months} months.
A Polish internal team would burn {pln_cost} PLN over {months} months.

---
Assumptions:
1. Rates based on US + Polish market averages (2025-2026)
   Sources: Salary.com, Glassdoor, Bulldogjob, NoFluffJobs, JustJoinIT, Devico, Qubit Labs
2. Senior fullstack developer (5+ years experience) as baseline
3. {test_note}
4. Does not include: marketing, legal, hosting/infrastructure, ongoing maintenance
5. Polish rates: B2B net (developer take-home). Software house rates include 30-40% margin.
6. 1 USD ~ 4.0 PLN (March 2026)
{extra_assumptions}
```

## Report Rules

- Present inside a code block for clean terminal-style rendering
- Round dollar amounts to nearest $100 in summaries, 2 decimal places in tables
- Round PLN to nearest 1000 PLN
- Polish context section is mandatory, always include
- Show PLN alongside USD for all Polish scenarios
- If confidence is low on any estimate, flag explicitly
