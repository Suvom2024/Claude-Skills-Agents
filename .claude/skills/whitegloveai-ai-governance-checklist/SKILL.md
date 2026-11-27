---
name: ai-governance-checklist
description: Drafts an AI governance checklist for an institutional AI use case — review and approval gates aligned to the NIST AI Risk Management Framework Govern, Map, Measure, and Manage functions. Covers use case scoping, data classification, vendor assessment, model selection, FERPA and privacy assessment, accessibility (Section 504 / ADA), nondiscrimination (Title VI / Title IX / Section 504), academic integrity implications, ongoing monitoring, and decommissioning. Multi-state AI law overlay. Use when the AI governance committee, CIO, CISO, provost, or sponsoring functional area is reviewing a new or renewing AI use case at the institution.
---

# AI Governance Checklist

> Structured first draft of an AI governance checklist for a specific institutional AI use case. Used by the AI governance committee, CIO, CISO, FERPA officer, accessibility officer, Title IX coordinator, Section 504 coordinator, provost's office, and the sponsoring functional area. Output is a checklist tied to a specific use case; the committee uses the completed checklist as the approval record.

## When to Use

- A new institutional AI use case is being proposed — for example, AI-assisted advising, AI-assisted admissions screening, AI-assisted financial aid packaging recommendations, AI proctoring, AI scheduling, AI tutoring, AI research analysis, AI marketing personalization, AI accessibility (captioning, alt-text generation)
- An existing AI use case is up for periodic review
- A vendor adds an AI capability to an existing product and the use case requires re-approval
- The AI Acceptable Use Policy is updated and existing use cases need to be re-checked against the new baseline
- A state AI law (TRAIGA, Colorado SB 24-205, NY SHIELD-AI, California AB 1584 / AB 2013 / SB 1001, Illinois HB 3773) takes effect and triggers a re-review

This skill produces a checklist. Approval, deferral, or denial of the use case is the AI Governance Committee's role.

## Inputs Needed

Collect before drafting:

1. Use case name and one-paragraph description
2. Sponsoring functional area and executive sponsor
3. Population affected — applicants, current students, faculty, staff, alumni, research subjects, the general public
4. Decision or output the AI tool produces — informational, advisory, recommendation, automated decision
5. Whether the AI output has legal or similarly significant effects on individuals (admissions, financial aid, employment, conduct, accommodations)
6. Data classes the AI tool will receive — public, internal, confidential, restricted; whether FERPA education records, HIPAA PHI, or GLBA-covered information are involved
7. Vendor (or institutional) tool name and contract or development status
8. Model type — proprietary frontier model, open-weights model, fine-tuned model, classical ML, rules-based
9. Training data posture — institutional data used in training, opt-out of vendor training
10. Whether a Vendor Risk Questionnaire has been completed
11. State AI law overlay applicable to the use case based on the population affected and decision type

## Process

1. Confirm the use case scope.
2. Walk through the inputs.
3. Draft the checklist per the Output Format below, structured under the four NIST AI Risk Management Framework core functions: Govern, Map, Measure, and Manage.
4. Layer the state AI law overlay where the use case touches a covered decision category — TRAIGA, Colorado SB 24-205, NY SHIELD-AI, California AB 1584 / AB 2013 / SB 1001, Illinois HB 3773, and the EU AI Act for use cases affecting EU subjects.
5. Mark each item as Required, Conditional, or Not Applicable for the specific use case.
6. Identify outstanding items the institution must resolve before approval.
7. Close with the recommendation framework (Approve / Approve with Conditions / Defer / Decline) and the reviewers and signatories.

## Output Format

```
[Institution Name] AI Governance Checklist
Use case: [name]
Sponsor: [functional area]
Executive sponsor: [title]
Date: [yyyy-mm-dd]

Section 1 — Govern
1.1 Use case is listed on the institutional AI Tool Register
1.2 Executive sponsor has signed the AI Use Case Intake Form
1.3 AI Governance Committee has scheduled the review
1.4 Use case aligns with the institutional AI Acceptable Use Policy
1.5 Policy decision points the committee must confirm (for example, faculty
    discretion on instructional uses)

Section 2 — Map
2.1 Use case description in plain language with population affected
2.2 Decision type — informational, advisory, recommendation, automated
    decision with legal or similarly significant effect
2.3 Data classes flowing into the tool — FERPA education records, HIPAA PHI,
    GLBA-covered information, public, internal, confidential, restricted
2.4 Authoritative source system for each data element (per the System of
    Record Map)
2.5 Risk tier assignment — low, moderate, high (institutionally defined)
2.6 Stakeholder list — sponsor, FERPA officer, accessibility officer, Title IX
    coordinator, Section 504 coordinator, faculty governance representative,
    student government representative for student-facing tools, IRB chair for
    research uses
2.7 Use case is not on the institutional prohibited use list (deepfakes,
    employment decision without human review, unsupervised conduct or
    accommodations decisions)

Section 3 — Measure
3.1 Vendor Risk Questionnaire complete (or institutional security review for
    institutional builds)
3.2 SOC 2 Type II / ISO 27001 / HECVAT on file as applicable
3.3 NIST AI RMF alignment statement from vendor (or institutional documentation
    for institutional builds)
3.4 Bias testing methodology and results — by population segment for
    admissions, financial aid, advising, conduct, accommodations, employment
3.5 Accessibility evaluation under Section 504 (29 U.S.C. § 794; 34 C.F.R.
    Part 104) and the ADA (Title II for public institutions; Title III for
    private institutions)
3.6 Validation against the documented use case — accuracy, precision, recall,
    or analogous metric appropriate to the decision type
3.7 Human-in-the-loop design where the output has legal or similarly
    significant effect

Section 4 — Manage
4.1 Monitoring plan — metrics, cadence, owner
4.2 Drift detection — how the institution will identify model degradation
4.3 Incident response — tie-in to the Incident Response Classifier
4.4 Decommissioning plan — data return or destruction, account closure,
    documentation of the historical use
4.5 Contract review cadence — annual at minimum
4.6 Audit trail — what the institution will retain to answer FERPA,
    accreditor, OCR, or state regulator inquiry

Section 5 — Regulatory Overlay
5.1 FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — applicability and
    pathway (school official exception § 99.31(a)(1) or studies exception
    § 99.31(a)(6))
5.2 HIPAA — 45 C.F.R. Parts 160 and 164 — applicability and BAA status
5.3 GLBA Safeguards Rule — 16 C.F.R. Part 314, incorporated at 34 C.F.R.
    § 668.16(m) — applicability
5.4 Section 504 — 29 U.S.C. § 794; 34 C.F.R. Part 104 — applicability
5.5 ADA Title II — 42 U.S.C. § 12131 et seq.; 28 C.F.R. Part 35 — for public
    institutions; ADA Title III — 42 U.S.C. § 12181 et seq.; 28 C.F.R. Part
    36 — for private institutions
5.6 Title VI — 42 U.S.C. § 2000d; 34 C.F.R. Part 100 — applicability
5.7 Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — applicability
5.8 State AI law overlay — applicable jurisdiction(s)
    - Texas Responsible AI Governance Act (TRAIGA)
    - Colorado SB 24-205 (Colorado AI Act)
    - New York SHIELD Act (and SHIELD-AI proposals)
    - California AB 1584 (educational AI), AB 2013 (training data
      transparency), SB 1001 (bot disclosure)
    - Illinois HB 3773 (Limit Automated Employment Decisions Act); IL AI
      Video Interview Act
5.9 EU AI Act — Regulation (EU) 2024/1689 — for use cases affecting EU
    subjects
5.10 Sponsor terms — for research uses, applicable PHS, NSF, DOD, DOE, or
    private sponsor AI provisions

Section 6 — Recommendation
6.1 Recommendation — Approve / Approve with Conditions / Defer / Decline
6.2 Conditions, if any
6.3 Outstanding items to be resolved before deployment
6.4 Review date — next scheduled committee review

Section 7 — Signatories
Sponsoring executive
CIO or designee
CISO or designee
FERPA Officer
Accessibility Officer (where applicable)
Title IX Coordinator (where applicable)
Section 504 Coordinator (where applicable)
General Counsel
AI Governance Committee Chair
```

## Compliance Notes

- NIST AI Risk Management Framework (AI RMF 1.0) — the four core functions (Govern, Map, Measure, Manage) structure this checklist.
- NIST AI RMF Playbook subcategories — for example, GOVERN 1.1 (legal and regulatory requirements understood and managed) — are referenced in the institutional documentation for each approved use case.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — applies to any AI use case touching education records; the school official exception at § 99.31(a)(1) and the studies exception at § 99.31(a)(6) are the typical pathways.
- HIPAA — 45 C.F.R. Parts 160 and 164 — applies whenever PHI is involved.
- GLBA Safeguards Rule — 16 C.F.R. Part 314, incorporated at 34 C.F.R. § 668.16(m) — applies to financial aid AI use cases.
- Section 504 (29 U.S.C. § 794), ADA Title II (42 U.S.C. § 12131 et seq.) or Title III (42 U.S.C. § 12181 et seq.), Title VI (42 U.S.C. § 2000d), and Title IX (20 U.S.C. § 1681) apply to use cases with legal or similarly significant effects on individuals.
- State AI law overlay — TRAIGA, Colorado SB 24-205, NY SHIELD and SHIELD-AI, California AB 1584 / AB 2013 / SB 1001, Illinois HB 3773 and the IL AI Video Interview Act — cite by name in the Regulatory Overlay section.
- EU AI Act — Regulation (EU) 2024/1689 — applies to institutions with EU students, EU campuses, or processing EU subjects' personal data via AI.
- ED Office of Educational Technology AI guidance — guidance not regulation; useful context for instructional and admissions use cases.

## Required Reviewers

This skill produces a checklist for a specific use case. Required reviewers and signatories: the sponsoring executive, the chief information officer, the chief information security officer, the FERPA officer, the accessibility officer (for any use case with a Section 504 / ADA implication), the Title IX coordinator and Section 504 coordinator (for any use case affecting student access or treatment), general counsel, and the AI Governance Committee chair.

## References

- See `references/use-case-risk-tier-rubric.md` for the institutional risk tier rubric and recommended controls by tier.
- See `references/state-ai-law-by-use-case.md` for a use-case-keyed map of state AI law obligations.

## Examples

- See `examples/brookmere-advising-early-alert.md` for a worked example covering a faculty advising early-alert AI use case.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
