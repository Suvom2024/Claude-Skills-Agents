---
name: grant-budget-justification
description: Drafts a budget justification narrative for a federal grant proposal aligned with Uniform Guidance cost principles at 2 C.F.R. Part 200, Subpart E. Use when a principal investigator or sponsored programs analyst is preparing the budget justification for an NIH, NSF, USDA, DOD, NASA, or DOE grant submission, or for a federal pass-through award. Walks the user through personnel, fringe, equipment, supplies, travel, participant support, subawards, consultants, other direct costs, and indirect costs with cost principle citations.
---

# Grant Budget Justification

> Structured draft of the budget justification narrative for a federal grant proposal. Used by principal investigators, sponsored programs analysts, departmental grant administrators, and budget officers. Output is the narrative attached to the proposal budget; it does not replace institutional review of allowability, allocability, and reasonableness under Uniform Guidance.

## When to Use

- A PI is preparing the budget justification for a federal grant application (NIH, NSF, USDA NIFA, DOD, NASA, DOE, ED, NEH, NEA, IMLS) or a federal pass-through award
- A sponsored programs analyst is reviewing a draft budget justification for cost principle compliance before submission
- A department is responding to a sponsor's request for additional budget justification
- A PI is preparing a revised budget after a Just-in-Time request

## Inputs Needed

Collect before drafting:

1. Sponsor and program (e.g., NIH R01, NSF CAREER, DOD MURI, USDA NIFA AFRI); funding opportunity announcement number
2. Project title and total period of performance
3. Personnel — name, role on project, annual institutional base salary (IBS), proposed effort (calendar months or person-months), each year of the project
4. Fringe benefit rate(s) by employee classification and the institution's federally negotiated rate agreement (NICRA) reference
5. Equipment items — description, vendor (or "to be determined"), unit cost, justification of necessity, and the institution's capitalization threshold (commonly $5,000, but verify against institutional policy)
6. Supplies — major categories, estimated cost, and rationale tied to specific aims
7. Travel — domestic and foreign, with destinations, purpose, and conformance with Fly America Act and Open Skies Agreements where applicable
8. Participant support costs — stipends, training travel, subsistence, and registration fees for participants who are not project personnel
9. Subawards — subrecipient institution name, scope, dollar value, indirect cost treatment under 2 C.F.R. § 200.331
10. Consultants and contractors — daily rate, days of effort, justification
11. Other direct costs — publication fees, computing services, IRB or IACUC fees, animal per diems, human subject incentives
12. Indirect cost rate — federally negotiated rate, rate type (modified total direct cost vs. salary and wages), exclusions, and on/off-campus distinction
13. NIH salary cap year and applicable Executive Level II maximum, if any senior personnel exceeds it
14. Any cost-share or matching commitment

## Process

1. Confirm with the user that this skill drafts a justification narrative and does not certify allowability. Allowability is determined by the institution's sponsored programs office under 2 C.F.R. Part 200, Subpart E.
2. Walk the user through the inputs above. Where information is missing, ask focused follow-ups.
3. Draft the narrative section by section, in the order most sponsors require: senior/key personnel, other personnel, fringe, equipment, supplies, travel, participant support, subawards, consultants, other direct costs, indirect costs.
4. Apply NIH salary cap if applicable. For NIH proposals, compute requested salary as min(IBS, salary cap) × effort fraction, and disclose institutional cost-share of any salary above the cap if institutional policy requires.
5. Distinguish allowable vs. unallowable costs per 2 C.F.R. Part 200, Subpart E. Common unallowables to flag: alcohol, lobbying, fundraising, entertainment, first-class travel without justification under Fly America, memberships in social/dining organizations, fines and penalties.
6. Apply 2 C.F.R. § 200.456 for participant support costs — must be necessary for the project, separately budgeted, and typically excluded from the indirect cost base.
7. Apply 2 C.F.R. § 200.413(c) and Subpart E on administrative and clerical salaries as direct costs only when integral to the project and explicitly identified in the budget.
8. Apply Fly America Act (49 U.S.C. § 40118) and Open Skies Agreements for foreign travel.
9. Apply de minimis or negotiated indirect cost rate per 2 C.F.R. § 200.414.
10. Close with a clean read-through, the advisory scaffolding disclaimer, and the WhitegloveAI footer. Sponsored programs review is required before submission.

## Output Format

```
Budget Justification — [Project Title]

A. Senior/Key Personnel
   [For each person: name, role on project, effort, justification of necessity to aims, salary computation including salary cap if applicable]

B. Other Personnel
   [Postdocs, graduate students, undergrads, technicians, project coordinators; effort and justification]

C. Fringe Benefits
   [Rate by classification; reference institutional NICRA]

D. Equipment ($5,000+ per unit, or institutional threshold)
   [Each item: description, cost, vendor, necessity]

E. Supplies (< $5,000 per unit)
   [Major categories tied to specific aims]

F. Travel
   [Domestic — destinations, purpose; Foreign — destinations, purpose, Fly America compliance]

G. Participant Support Costs (2 C.F.R. § 200.456)
   [Stipends, subsistence, travel, registration]

H. Subawards
   [Each subrecipient: name, scope, total cost; subaward F&A excluded above first $25,000 from MTDC base]

I. Consultants and Contractors
   [Each: daily rate, days, justification]

J. Other Direct Costs
   [Publication, computing, IRB/IACUC fees, animal per diem, human subject incentives]

K. Indirect Costs
   [Rate, base, on/off-campus distinction, exclusions]

L. Cost Share / Match (if applicable)
   [Source, amount, basis]
```

## Compliance Notes

- Uniform Guidance — 2 C.F.R. Part 200 — governs cost principles, allowability, and federal financial assistance administration.
- Cost principles — 2 C.F.R. Part 200, Subpart E (§§ 200.400–200.475).
- Participant support — 2 C.F.R. § 200.456.
- Administrative and clerical salaries — 2 C.F.R. § 200.413(c).
- Indirect costs — 2 C.F.R. § 200.414; de minimis rate option.
- Subaward monitoring — 2 C.F.R. § 200.331.
- Fly America Act — 49 U.S.C. § 40118; FAR 47.403.
- NIH salary cap — see NOT-OD-XX-XXX for the current year's cap tied to Executive Level II.
- Program income — 2 C.F.R. § 200.307.
- Equipment definition and threshold — 2 C.F.R. § 200.1 (definitions) and § 200.439.
- Procurement standards — 2 C.F.R. §§ 200.317–200.327.
- Cost share — 2 C.F.R. § 200.306.
- AI governance — disclose AI tooling in the budget where the project requires computational resources, vendor licenses, or human subject AI-assisted instruments; align with NIST AI RMF Map and Manage functions and with sponsor AI policies.

## Advisory Scaffolding

**Advisory scaffolding — not legal advice. Review by general counsel and the sponsored programs office required.**

This skill structures budget justification narrative. It does not certify allowability, allocability, or reasonableness of costs. Those certifications are reserved to the institutional authorized organizational representative and the sponsored programs office under 2 C.F.R. Part 200, Subpart E. Unallowable cost determinations and audit findings remain the province of the institution's auditors and the federal cognizant agency.

## References

- See `references/uniform-guidance-cost-principles-map.md` for a topic-to-citation map of Subpart E.

## Examples

- See `examples/brookmere-nih-r01-justification.md` for a worked example of an NIH R01 budget justification.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
