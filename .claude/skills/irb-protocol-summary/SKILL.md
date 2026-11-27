---
name: irb-protocol-summary
description: Structures a human subjects research protocol summary for IRB submission, organizing principal investigator information, study design, subject population, risks and benefits, recruitment, informed consent, data handling, and conflict-of-interest disclosure under the Common Rule (45 C.F.R. § 46). Use when a faculty member, graduate student, or sponsored programs analyst needs a structured first draft to attach to the institution's IRB application of record. Does NOT determine exempt, expedited, or full-board review category — that determination is reserved to the IRB chair or designee under 45 C.F.R. § 46.110.
---

# IRB Protocol Summary

> Structured first draft of a human subjects research protocol summary for IRB submission. Used by principal investigators, study coordinators, graduate students preparing thesis or dissertation protocols, and sponsored programs analysts. Output is the narrative body the institution attaches to its IRB application of record; it is not the application itself, and it does not pre-empt the IRB's review category determination.

## When to Use

- A principal investigator is preparing a new IRB submission and needs a structured first draft
- A graduate student is drafting a thesis or dissertation protocol that involves human subjects
- A study coordinator is converting a sponsor-supplied protocol into the institution's IRB application format
- A faculty member is updating a previously approved protocol after a change in design, instruments, or personnel
- A sponsored programs analyst is helping a PI assemble materials before routing to the IRB office

Do not use this skill to determine review category (exempt, expedited, full-board), to assert that the study meets a specific exemption under 45 C.F.R. § 46.104, or to issue an IRB approval. Those acts are reserved to the IRB under 45 C.F.R. § 46.108 and § 46.110.

## Inputs Needed

Collect before drafting:

1. Principal investigator's name, department, faculty rank, and role (PI, co-investigator, faculty advisor, student investigator)
2. Funding source and award number, if any; whether the work is supported by a Common Rule department or agency, by an institutional fund, or unfunded
3. Title of the study
4. Background and significance — what gap in knowledge the study addresses, in two to four sentences of plain language
5. Specific aims or research questions
6. Study design — observational, interventional, survey-based, secondary data analysis, biospecimen analysis, or other
7. Subject population — inclusion and exclusion criteria, planned sample size, whether any HHS subpart populations are involved (pregnant women, fetuses, and neonates under 45 C.F.R. § 46 Subpart B; prisoners under Subpart C; children under Subpart D)
8. Recruitment plan and recruitment materials
9. Procedures the subject will undergo, including any interventions, surveys, interviews, biospecimens, or record reviews
10. Risks of participation, including physical, psychological, social, legal, and economic risks
11. Anticipated benefits to subjects and to society
12. Informed consent process, including waiver requests under 45 C.F.R. § 46.116(f) if applicable, and assent process for minors under Subpart D
13. Data collection, storage, retention, and de-identification approach, including any limited data set or honest broker arrangement
14. Whether the study involves Protected Health Information; if so, the HIPAA pathway (authorization, waiver of authorization under 45 C.F.R. § 164.512(i), limited data set with data use agreement, or de-identified data under 45 C.F.R. § 164.514)
15. Conflict of interest disclosures relevant to the protocol
16. Whether the investigator is using any AI tools in the research — for analysis, for transcription of subject interviews, for synthetic data generation, or in subject-facing instruments

## Process

1. Confirm with the user that this is a structured summary for IRB review, not an IRB determination. State that the IRB will assign the review category.
2. Walk the user through the inputs above. Where information is missing, ask focused follow-ups rather than guessing.
3. Draft the protocol summary using the Output Format below.
4. Flag any element that materially affects review category — Subpart B/C/D populations, deception, waiver of informed consent, Certificate of Confidentiality candidacy, biospecimen banking, data sharing with external collaborators, international research sites, AI-assisted data processing — and note that the IRB will weigh these factors.
5. If the protocol involves HHS-funded research that touches Subpart B, C, or D populations, include the relevant subpart in the citation list and route the user to the IRB office for subpart-specific guidance.
6. If the protocol involves PHS-funded research, remind the PI that financial conflict of interest disclosures under 42 C.F.R. Part 50, Subpart F must be on file before expenditure.
7. Close with the advisory scaffolding disclaimer.

## Output Format

```
Protocol Summary
Principal Investigator: [name, rank, department]
Co-investigators / faculty advisor: [as applicable]
Funding source / award number: [or "Unfunded — institutional"]
Title: [study title]

1. Background and Significance
   [Two to four sentences of plain-language background.]

2. Specific Aims / Research Questions
   [Numbered list.]

3. Study Design
   [Type of study and a brief description.]

4. Subject Population
   [Inclusion / exclusion criteria, sample size, vulnerable populations under 45 C.F.R. § 46 Subparts B/C/D if applicable.]

5. Recruitment
   [Recruitment plan and materials, with referenced flyers or scripts attached.]

6. Procedures
   [What the subject will do; estimated time burden.]

7. Risks
   [Physical, psychological, social, legal, economic.]

8. Benefits
   [To subjects and to society.]

9. Informed Consent
   [Process; waiver request under 45 C.F.R. § 46.116(f) if applicable; assent for minors under Subpart D.]

10. Data Handling
    [Collection, storage, retention, de-identification, sharing.]

11. HIPAA Considerations (if PHI is involved)
    [Authorization / waiver / limited data set / de-identified.]

12. Conflict of Interest
    [Significant financial interests disclosed under 42 C.F.R. Part 50, Subpart F (PHS) or institutional policy.]

13. AI Tool Use (if any)
    [Tool, purpose, data sent to vendor, subject-facing use, NIST AI RMF risk considerations.]
```

## Compliance Notes

- Common Rule — 45 C.F.R. § 46, Subpart A — governs all federally funded human subjects research and, by institutional federalwide assurance, typically all human subjects research at the institution.
- HHS additional protections — 45 C.F.R. § 46 Subparts B, C, D — apply to pregnant women, fetuses, and neonates; prisoners; and children.
- HIPAA — 45 C.F.R. Parts 160 and 164 — applies whenever Protected Health Information is involved.
- Financial conflict of interest — 42 C.F.R. Part 50, Subpart F (PHS) and 45 C.F.R. Part 94 (NSF) — disclosure must be on file before expenditure.
- FDA-regulated research follows 21 C.F.R. Parts 50 and 56; cite when the study involves an investigational drug, device, or biologic.
- NIST AI Risk Management Framework applies to any AI-assisted analysis, transcription, or subject-facing component; document tooling and data flows.
- Retention — IRB records under 45 C.F.R. § 46.115 require retention for at least three years after completion of the research.

## Advisory Scaffolding

**Advisory scaffolding — not legal advice. Review by general counsel and IRB chair required.**

This skill structures information for IRB review. It does not declare the study exempt, expedited, or full-board. It does not waive informed consent. It does not approve the research. Those acts are reserved to the IRB under 45 C.F.R. §§ 46.108 and 46.110.

## References

- See `references/common-rule-citation-map.md` for a quick map of Common Rule sections by topic.
- See `references/subpart-population-checklist.md` for a Subparts B/C/D quick checklist.

## Examples

- See `examples/brookmere-survey-protocol.md` for a worked example of a low-risk anonymous survey protocol summary.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
