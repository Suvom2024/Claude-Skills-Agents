---
name: fiscal-year-end-report
description: Drafts the narrative section of a fiscal year-end financial report — variance analysis, key revenue and expense drivers, unrestricted vs. restricted fund performance, endowment performance summary, and forward outlook. Multi-version framing for GASB (public institutions) or FASB ASC 958 (private not-for-profits). Use when the controller, CFO, or director of accounting needs the prose section that accompanies the audited financial statements or the management discussion and analysis (MD&A).
---

# Fiscal Year-End Report

> Structured narrative for the fiscal year-end financial report. Used by controllers, directors of accounting, CFOs, and vice presidents for finance. Output is the prose that frames the audited statements — the MD&A for public institutions, the executive financial summary for private institutions, and the board fiscal year-end report common to both. The skill does not produce the audited statements themselves and does not substitute for the external auditor's report.

## When to Use

- The controller is preparing the management discussion and analysis (MD&A) for a public institution's audited annual financial report under GASB
- A private institution's CFO is preparing the executive financial summary that accompanies the audited financial statements under FASB ASC 958
- The board's audit and finance committee has requested a fiscal year-end report that frames the audited statements
- The cabinet needs a fiscal year-end summary for distribution to the campus community
- A bond rating agency or continuing disclosure filing requires year-end performance narrative
- The president or chancellor needs a written summary of the closed fiscal year before the all-campus address

Do not use this skill to close the books, to issue financial statements, to issue an audit opinion, or to commit the institution to any prospective number. Those acts belong to the controller's office, the external auditor, and the CFO.

## Inputs Needed

Collect before drafting:

1. Institution type — public (GASB) or private (FASB ASC 958)
2. Fiscal year just closed and prior fiscal year comparator
3. Total revenue, with breakdown by source (tuition and fees net of scholarship allowance, state appropriation, federal grants and contracts, state and local grants and contracts, private grants and contracts, gifts, endowment payout, investment income, auxiliary revenue, other operating, other non-operating)
4. Total expense, with breakdown by function (instruction, research, public service, academic support, student services, institutional support, operation and maintenance of plant, scholarships and fellowships, auxiliary, depreciation, interest)
5. Change in net position (GASB) or change in net assets (FASB), with split between without donor restrictions and with donor restrictions for private institutions
6. Restricted vs. unrestricted operating performance — operating margin without restrictions
7. Endowment performance — beginning market value, gifts, withdrawals, investment return, ending market value, payout rate, trailing returns (1-, 3-, 5-, 10-year)
8. Cash and investments — operating cash, days cash on hand, investment policy compliance
9. Debt position — total outstanding bonded debt by series, debt service coverage ratio, key covenants
10. Notable one-time items — gain or loss on sale, settlement, restructuring charge, federal recovery, large gift
11. Composite score inputs for Title IV institutions — primary reserve ratio, equity ratio, net income ratio (private) or applicable public-institution metrics (34 C.F.R. § 668.172)
12. Audit status — opinion type (unmodified, modified, qualified, adverse, disclaimer), material weaknesses or significant deficiencies identified, single audit findings (if any)
13. Forward outlook factors — enrollment, state appropriation, market conditions, regulatory environment
14. AI tool usage in year-end close, variance analysis, or report drafting — for NIST AI RMF disclosure

## Process

1. Confirm with the user the institution type, the framework (GASB or FASB ASC 958), and the audience (audit committee, board, bond holders, campus, sponsors).
2. Walk through the inputs. Where figures are still preliminary, mark them as preliminary and unaudited.
3. For public institutions, structure the narrative as an MD&A consistent with GASB 34 / GASB 35.
4. For private institutions, structure the narrative as an executive financial summary consistent with FASB ASC 958 net asset classifications.
5. Identify the three to five most important variance drivers and explain them in plain language; do not bury them in footnotes.
6. For the endowment performance summary, present beginning value, gifts, withdrawals, investment return, ending value, payout rate, and trailing returns benchmarked against the institution's policy benchmark.
7. For Title IV institutions, calculate or cite the composite score components and flag the result against 34 C.F.R. § 668.172.
8. If the audit identified any material weakness, significant deficiency, or single audit finding, route the user to the audit-response-helper skill.

## Output Format

```
Fiscal Year-End Report
Institution: [name]
Framework: [GASB 34/35 — public  |  FASB ASC 958 — private]
Fiscal Year: [FY ended date]
Status: [Preliminary unaudited  |  Audited]

1. Executive Summary
   [Three to five sentences: total revenue, total expense, change in net position / net assets,
   operating margin, headline drivers.]

2. Revenue Performance
   [By source. Tuition and fees net of scholarship allowance; state appropriation; federal grants
   and contracts; state, local, and private grants and contracts; gifts; endowment payout;
   investment income; auxiliary; other.]

3. Expense Performance
   [By function. Instruction; research; public service; academic support; student services;
   institutional support; O&M of plant; scholarships and fellowships; auxiliary; depreciation;
   interest.]

4. Operating Margin
   [Operating revenue minus operating expense, with commentary on margin compression or expansion.]

5. Restricted vs. Unrestricted Performance
   [GASB: net investment in capital assets, restricted, unrestricted.
   FASB: without donor restrictions, with donor restrictions.]

6. Endowment Performance
   [Beginning market value, gifts, withdrawals, investment return (with policy benchmark),
   ending market value, payout rate, trailing 1-, 3-, 5-, 10-year returns.]

7. Debt Portfolio
   [Outstanding bonded debt by series; debt service coverage; key covenants; rating.]

8. Title IV Financial Responsibility (if applicable)
   [Composite score components under 34 C.F.R. § 668.172; result; trend.]

9. Notable One-Time Items
   [Gains, losses, settlements, restructuring charges, large gifts, federal recoveries.]

10. Audit Status
    [Opinion type; material weaknesses or significant deficiencies; single audit findings.]

11. Outlook
    [Enrollment, state appropriation, market, regulatory, capital plan.]

12. AI Tool Use in Year-End Close (if any)
    [Tool, purpose, NIST AI RMF risk notes, human review attestation.]
```

## Compliance Notes

- Public institutions follow GASB. Key standards: GASB 34 (basic financial statements and MD&A), GASB 35 (public colleges and universities), GASB 68 (pensions), GASB 75 (other postemployment benefits), GASB 87 (leases).
- Private not-for-profit institutions follow FASB Accounting Standards Codification 958. Net assets classified as without donor restrictions or with donor restrictions.
- Single Audit Act — 31 U.S.C. § 7501 et seq. and 2 C.F.R. Part 200, Subpart F — applies to institutions expending $1,000,000 or more in federal awards (threshold confirmed against the current OMB Compliance Supplement before drafting).
- Title IV financial responsibility — 34 C.F.R. §§ 668.171–177 — and composite score — 34 C.F.R. § 668.172 — applies to Title IV-participating private institutions and zone or failing scores trigger reporting and possible letter of credit.
- IRS Form 990 — 26 U.S.C. § 6033; 26 C.F.R. § 1.6033-2 — applies to private institutions; UBIT reporting on Form 990-T under 26 U.S.C. §§ 511–514.
- Continuing disclosure obligations under SEC Rule 15c2-12 at 17 C.F.R. § 240.15c2-12 require annual filings on EMMA for institutions with outstanding municipal debt.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — restricts any inclusion of personally identifiable student information in published financial reports.
- AI governance — NIST AI Risk Management Framework — applies to AI tools used in close-the-books variance commentary, narrative drafting, or analytics.
- Retention — audited annual financial statements typically retained permanently; working papers seven years; confirm institutional retention schedule.

## Reviewer Expectations

This skill produces a draft for review by the institution's general counsel, the controller, and the CFO or vice president for finance and administration. For audited reports, the external auditor must review any narrative that accompanies the audited statements before the report is released.

## References

- See `references/mdna-elements-gasb.md` for the MD&A elements expected under GASB 34.
- See `references/net-asset-classifications-fasb-958.md` for the FASB ASC 958 net asset framework.

## Examples

- See `examples/brookmere-fy2026-mdna.md` for a worked example of an MD&A for a public-research-style institution.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
