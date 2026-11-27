---
name: board-briefing-memo
description: Drafts a memo from the president or chief of staff to the board chair or full board on a current institutional matter — finances, enrollment, athletics, accreditation, legislative or regulatory, legal, or strategic. Use when the cabinet needs a concise, evidence-based briefing for the board between regularly scheduled meetings or in advance of a regularly scheduled meeting. Output is action-oriented, cites the underlying data and authority, distinguishes information items from action items, and is reviewable by general counsel before transmittal.
---

# Board Briefing Memo

> Concise, evidence-based briefing memo from the president or chief of staff to the board chair or to the full board. Used between regularly scheduled meetings or in advance of one. Output identifies the question for the board, the relevant facts, the options, the recommendation, and the next decision point.

## When to Use

- A material financial event has occurred or is anticipated — covenant change, rating action, audit finding, unexpected variance to budget
- An enrollment or retention indicator has moved enough to warrant board attention
- An accreditation event has occurred or is approaching — a focused visit, a request for monitoring, a quality enhancement plan milestone, a substantive change notification
- A legal matter has matured to a point where the board needs to know — significant litigation filed or resolved, settlement under consideration, regulatory inquiry received
- A legislative or regulatory development at the federal or state level affects the institution
- An athletics compliance matter has surfaced — NCAA inquiry, eligibility issue affecting a roster, conference realignment
- A strategic decision is ripening — a major partnership, a real estate transaction, a new program approval, a fundraising milestone
- The board chair has asked for an update on a matter previously raised

Do not use this skill to draft formal board resolutions or meeting minutes — those use the `resolution-drafter` and `minutes-drafter` skills in the board-of-regents plugin.

## Inputs Needed

Collect before drafting:

1. Sender — the president, the chief of staff, the general counsel, or another senior officer authorized to write to the board
2. Recipient — the board chair, the executive committee chair, a standing committee chair, or the full board
3. Subject in one sentence
4. Whether the memo is informational, decisional, or pre-decisional (preparing the board for a future vote)
5. Underlying facts and data — dollar amounts, headcounts, dates, regulatory citations, audit findings, court filings as applicable
6. Source of each fact — institutional research office, finance, audited statements, accreditor letter, court docket, news source
7. Risk factors — financial, legal, reputational, accreditation, operational
8. Options if the memo is decisional
9. Recommendation if the president has one
10. Next decision point or timeline
11. Whether the matter is privileged — if so, mark the memo "Attorney–Client Privileged Communication" only with general counsel's concurrence, and route accordingly
12. Confidentiality classification — public, board-only, executive-session only

## Process

1. Confirm the recipient and classification with the user. A memo intended for the full board reads differently from a memo for the board chair only.
2. Confirm whether the memo is informational, decisional, or pre-decisional. The structure follows from that decision.
3. Draft the memo using the Output Format below. Lead with the question, not with the background.
4. Cite the source of every numeric or factual claim in line — "(Source: audited FY2025 financial statements, page 14)" — so the board can verify without asking.
5. Distinguish information items from action items in a closing section.
6. Identify general counsel review status at the top. If the memo touches litigation, settlement, personnel action, or regulatory exposure, recommend that general counsel review before transmittal.
7. Note the executive session implication — many board matters fall within the executive session exceptions of state open meetings law for public institutions, including pending litigation, personnel, real estate, security, and trade secrets. Confirm with general counsel for public institutions.

## Output Format

```
MEMORANDUM

TO: [Board chair / committee chair / full board]
FROM: [President / chief of staff / general counsel]
DATE: [Date]
RE: [Subject in one sentence]
CLASSIFICATION: [Public / Board Confidential / Executive Session]
COUNSEL REVIEW: [Completed by / Pending with]

Question for the Board
[One paragraph naming the question, action, or update.]

Background
[Two to four short paragraphs of facts with in-line source citations.]

Analysis
[Risk factors — financial, legal, reputational, accreditation, operational.]

Options
[Numbered options if the memo is decisional or pre-decisional.]

Recommendation
[The president's recommendation, if any, with brief rationale.]

Next Steps and Timeline
[What happens next; what the board is asked to do and when.]

Attachments
[List]
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — limits what the board memo may say about individual students by name. Aggregate enrollment and academic data are appropriate; identifying student matters typically require executive session and general counsel review.
- Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — board memos on Title IX matters describe the program and any institutional risk, not individual cases.
- HEA Program Participation Agreement — 20 U.S.C. § 1094 — board memos that reference Title IV compliance must align with the institution's signed PPA and Annual Security Report.
- Clery Act — 20 U.S.C. § 1092(f); 34 C.F.R. § 668.46 — annual Clery statistics reported to the board should match what is filed and posted.
- Federal recognition of accreditors — 34 C.F.R. Part 602 — accreditation memos cite the institution's accreditor by name and the relevant standard.
- Uniform Guidance — 2 C.F.R. Part 200 — board memos on grant-funded activity reference the Uniform Guidance where audit, allowable cost, or subrecipient monitoring questions are at issue.
- State open meetings law — for public institutions, executive session topics are defined by state statute; board memos that contain executive-session content should be classified accordingly.
- General counsel review is required before transmittal on any memo that touches litigation, personnel action, settlement, regulatory inquiry, or external investigation.
- AI governance — NIST AI Risk Management Framework — if AI is used to draft or summarize, document the tooling and the verification that numerics and citations are correct.

## References

- See `references/memo-classification-guide.md` for a guide to public, board-confidential, and executive-session classifications.
- See `references/data-source-citation-patterns.md` for in-line citation patterns the board can verify.

## Examples

- See `examples/brookmere-enrollment-variance-memo.md` for a worked enrollment variance briefing memo.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
