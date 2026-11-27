---
name: audit-response-helper
description: Drafts the institution's management response to an external audit finding — Single Audit finding under 2 C.F.R. Part 200, Subpart F, financial statement audit finding, Title IV program review finding under 34 C.F.R. Part 668, NCAA financial audit finding, or IRS Form 990 examination. Covers acknowledgment, corrective action plan, responsible party, completion date, and any right of appeal. Use when the controller, internal auditor, or compliance officer needs the management response that will be bound into the audit report or transmitted to the funding agency.
---

# Audit Response Helper

> Structured first draft of management's response to an external audit finding. Used by controllers, internal auditors, compliance officers, financial aid directors, sponsored programs directors, athletics business officers, and tax officers. Output is the management response that will be bound into the audit report, transmitted to the awarding agency, or filed with the relevant external body. The skill does not agree or disagree with a finding on the institution's behalf and does not substitute for legal or technical review.

## When to Use

- The external auditor has issued a Single Audit finding under 31 U.S.C. § 7501 et seq. and 2 C.F.R. Part 200, Subpart F, and the institution must include a corrective action plan in the audit report
- The external auditor has issued a financial statement audit finding (material weakness, significant deficiency, or other matter) and management must respond
- The U.S. Department of Education has issued a Title IV program review finding under 34 C.F.R. Part 668 and the financial aid office must respond
- The NCAA's independent accountant has issued a finding from the agreed-upon procedures engagement under NCAA Bylaw 6.2.3 and the athletics business office must respond
- The IRS has issued findings from a Form 990 or Form 990-T examination under 26 C.F.R. § 1.6033-2 and the tax officer must respond
- A state agency (state auditor, state board, state attorney general) has issued an audit finding requiring a response
- The institution's internal audit function has issued a finding to a department and the department head must respond

Do not use this skill to agree or disagree with the audit conclusion as a matter of fact or law, to settle the matter with the agency, or to commit the institution to specific compliance steps without the responsible officer's approval. Those acts belong to the named institutional officer with technical and legal review.

## Inputs Needed

Collect before drafting:

1. Source of the finding — external financial statement audit, Single Audit under 2 C.F.R. Part 200, Title IV program review under 34 C.F.R. Part 668, NCAA agreed-upon procedures, IRS Form 990 examination, state audit, internal audit
2. Auditor or examining agency name
3. Finding reference number and title as stated in the audit report or program review report
4. Date the finding was issued and the response due date
5. Category — material weakness, significant deficiency, compliance finding, questioned cost, immaterial matter, recommendation
6. Federal program (CFDA / ALN number) and award number, if applicable
7. Questioned cost amount, if applicable
8. Full text of the finding (criteria, condition, cause, effect, recommendation) — the standard "5 Cs" in audit reporting
9. The responsible institutional unit and the named institutional officer
10. The institution's position — concur, partially concur, do not concur — and the reasoning, if the responsible officer has provided it
11. The corrective action plan — actions, milestones, completion date, responsible party
12. Recurrence flag — is this a repeat finding from a prior audit? If yes, what is the institution's elevated response?
13. Right of appeal — does the institution have an administrative right to appeal the finding, and is the institution preserving that right?
14. AI tool usage in drafting or analyzing the finding — for NIST AI RMF disclosure

## Process

1. Confirm with the user the source of the finding and the response deadline. Audit responses are deadline-driven; missing a deadline can convert a finding into an enforcement action.
2. Read back the finding text in the standard 5-C structure to confirm shared understanding before drafting.
3. Ask whether the institution concurs, partially concurs, or does not concur. Do not pre-empt this judgment; it belongs to the responsible officer with general counsel input.
4. For a Single Audit finding, ensure the corrective action plan complies with 2 C.F.R. § 200.511(c): name of the contact person responsible for corrective action, corrective action planned, and anticipated completion date.
5. For a Title IV program review, ensure the response cites the precise Title IV section at issue (often 34 C.F.R. Part 668 and the applicable Title IV regulatory subpart) and addresses questioned costs separately from compliance findings.
6. For a NCAA agreed-upon procedures finding, ensure the response is consistent with NCAA Bylaw 6.2.3 reporting expectations and the institution's athletics conference protocols.
7. For an IRS Form 990 examination, ensure the response addresses the specific Form 990 or 990-T schedule and line and the related Code section (26 U.S.C. § 501(c)(3), 26 U.S.C. §§ 511–514 for UBIT, or other).
8. If the finding is a repeat finding, treat it with elevated rigor; include the prior corrective action plan, why it did not resolve the underlying issue, and what is different in the new plan.
9. Preserve appeal rights explicitly where they exist.

## Output Format

```
Management Response to Audit Finding

Auditor / Examining Agency: [name]
Finding Reference: [number and title]
Date Finding Issued: [date]
Response Due: [date]
Category: [material weakness / significant deficiency / compliance / questioned cost / other]
Federal Program (if applicable): [CFDA/ALN; award number]
Questioned Cost (if applicable): [$ amount]

1. Restatement of Finding
   [Criteria, condition, cause, effect, recommendation — the auditor's 5 Cs as stated.]

2. Management's Position
   [Concur / partially concur / do not concur, with reasoning.]

3. Corrective Action Plan
   [Action 1: description, responsible party, target completion date.
   Action 2: description, responsible party, target completion date.
   ...]

4. Responsible Officer and Contact
   [Name, title, email, phone — the institution's named contact for corrective action follow-up.]

5. Repeat Finding Discussion (if applicable)
   [Prior finding citation; what was previously planned; why it did not resolve; what is different now.]

6. Appeal Rights Preservation (if applicable)
   [Notice that the institution preserves any right to appeal or otherwise contest the finding.]

7. Supporting Documentation
   [List of attached evidence and references.]

8. AI Tool Use in Drafting (if any)
   [Tool, purpose, NIST AI RMF risk notes, human review attestation.]
```

## Compliance Notes

- Single Audit Act — 31 U.S.C. § 7501 et seq. — and the Uniform Guidance audit requirements at 2 C.F.R. Part 200, Subpart F. The corrective action plan content requirements appear at 2 C.F.R. § 200.511(c). Schedule of findings and questioned costs at 2 C.F.R. § 200.515(d).
- Federal awarding agency follow-up under 2 C.F.R. § 200.521 — the cognizant or oversight agency may issue management decisions on audit findings.
- Title IV program reviews are conducted under 34 C.F.R. Part 668 (general Title IV regulations) with subpart references depending on the area at issue (verification — Subpart E; institutional eligibility and certification — Subpart B; financial responsibility — 34 C.F.R. §§ 668.171–177).
- NCAA agreed-upon procedures under NCAA Bylaw 6.2.3 (Division I) and parallel provisions for Divisions II and III.
- IRS examinations cite specific Code sections. For UBIT issues: 26 U.S.C. §§ 511–514. For exempt status: 26 U.S.C. § 501(c)(3). Form 990 reporting: 26 C.F.R. § 1.6033-2.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — restricts inclusion of personally identifiable student information in published audit responses; redact accordingly.
- State audits operate under state statutory authority; check the state auditor's protocols for response format and timing.
- AI governance — NIST AI Risk Management Framework — applies to any AI tool used in drafting or analyzing audit responses.
- Retention — audit reports, working papers, and management responses retained per institutional records retention schedule; Single Audit records retained at least three years per 2 C.F.R. § 200.334 unless extended by the awarding agency.

## Reviewer Expectations

This skill produces a draft for review by the institution's general counsel, the controller, the CFO or vice president for finance and administration, and the responsible program officer (financial aid director, sponsored programs director, athletics business officer, tax officer). Where questioned costs or material legal exposure exist, outside counsel review is appropriate.

## References

- See `references/single-audit-finding-anatomy.md` for the 5-C structure of audit findings and the Uniform Guidance reporting requirements.

## Examples

- See `examples/brookmere-single-audit-finding-response.md` for a worked example of a Single Audit finding response.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
