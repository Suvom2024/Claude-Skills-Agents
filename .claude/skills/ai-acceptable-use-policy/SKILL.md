---
name: ai-acceptable-use-policy
description: Drafts the institution's AI Acceptable Use Policy covering permitted uses, prohibited uses, FERPA-protected data handling in AI tools, sensitive data restrictions, vendor approval pathway, classroom and research considerations, faculty/staff and student rules, attribution and authorship, and the policy review cadence. Anchored to the NIST AI Risk Management Framework (Govern, Map, Measure, Manage) with multi-state AI law overlay. Use when the CIO, CISO, provost, or AI governance committee needs a structured first draft to circulate for review by general counsel, the FERPA officer, faculty senate, and the information security officer.
---

# AI Acceptable Use Policy

> Structured first draft of the institution's AI Acceptable Use Policy. Used by the CIO, CISO, AI governance committee, provost's office, and faculty senate technology subcommittee. Output is a policy draft suitable for institutional review; it is not a final policy until reviewed and adopted under the institution's standard policy approval process.

## When to Use

- The institution is adopting its first AI Acceptable Use Policy
- An existing AI policy is up for the standard review cycle and needs a refreshed draft
- A new AI tool category — enterprise LLM, AI coding assistant, AI proctoring, AI advising, AI admissions, AI research analysis — triggers a policy update
- The AI governance committee is preparing an annual report and needs a policy baseline to compare against current practice
- A state AI law (Texas Responsible AI Governance Act, Colorado SB 24-205, New York SHIELD-AI proposals, California AB 1584 / AB 2013 / SB 1001, Illinois HB 3773) takes effect and the policy needs to incorporate the new obligations
- The institution is responding to a regional accreditor request for documentation of AI governance

This skill produces a policy draft. Adoption is reserved to the institution's policy approval body — typically the cabinet, board, or designated policy committee.

## Inputs Needed

Collect before drafting:

1. Institution type — public, private, religiously affiliated, community college, R1, regional comprehensive, professional school
2. Scope of the policy — does it apply to faculty, staff, students, contractors, affiliates, and visitors, or some subset
3. Existing data classification scheme — typically public, internal, confidential, and restricted; if none exists, the policy will establish one
4. Approved enterprise AI tools, if any — name, vendor, contract status, data processing agreement on file
5. AI use cases under consideration — instruction, advising, admissions, financial aid, research, IT operations, marketing, student services, accessibility
6. Existing related policies — FERPA, information security, research integrity, academic integrity, copyright, accessibility
7. Applicable state AI law overlay — Texas, Colorado, New York, California, Illinois, or other jurisdiction; whether the institution serves EU students subject to the EU AI Act
8. Governance structure — whether the institution has an AI governance committee, an AI review board, or assigns AI oversight to existing IT governance
9. Review cadence — annual is the default; faster if a state law is changing or a new AI capability is being adopted

## Process

1. Confirm the institution and the policy scope.
2. Walk through the inputs.
3. Map the policy to the four NIST AI Risk Management Framework core functions — Govern, Map, Measure, Manage — so the institution can demonstrate alignment to accreditors, auditors, and regulators.
4. Draft each section per the Output Format below.
5. Layer in the applicable state AI law and EU AI Act overlay in the Legal Backdrop section, plus the citation list in the Compliance Notes section.
6. Mark each section that requires institutional decisions — for example, whether students may use generative AI on coursework absent faculty authorization — as a decision point, with the default the skill recommends.
7. Close with the review cadence and reviewer list.

## Output Format

```
[Institution Name] — Artificial Intelligence Acceptable Use Policy

1. Purpose and Scope
   [Why the policy exists; whom it covers — faculty, staff, students, contractors, affiliates.]

2. Definitions
   [AI tool, generative AI, automated decision system, training data, model output, AI vendor,
   sensitive institutional data, education record, Protected Health Information,
   GLBA-covered information.]

3. Data Classification and Permitted Use
   [Public, internal, confidential, restricted; what classes of data may be entered into
   which classes of AI tool; FERPA-protected education records, HIPAA PHI from the
   student health center, GLBA-covered financial aid data, research data subject to
   sponsor restrictions, export-controlled data.]

4. Approved Tools and Vendor Approval Pathway
   [Enterprise approved tools; how to request a new tool; the vendor risk questionnaire
   gate; data processing agreement requirement; AI governance committee review.]

5. Prohibited Uses
   [Automated decisions with legal or similarly significant effects on individuals without
   human review; entry of FERPA-protected records or HIPAA PHI into unapproved tools;
   deepfakes of identifiable institutional community members; AI use that violates
   academic integrity, accreditor expectations, or research integrity standards;
   training third-party public models on institutional data.]

6. Classroom and Coursework Use
   [Faculty authority to set course-level AI use policy; required syllabus disclosure;
   default rule absent faculty direction; student attribution expectations; accommodations
   under Section 504 / ADA Title II or III.]

7. Research Use
   [Coordination with the IRB, the research integrity officer, sponsor terms, and the
   institutional data steward; AI-assisted analysis disclosure; subject-facing AI
   instruments requiring IRB review.]

8. Faculty and Staff Workplace Use
   [Internal productivity; advising and student services use; HR and personnel decisions;
   the rule that automated employment decisions require human review.]

9. Attribution, Authorship, and Intellectual Property
   [Disclosure of AI assistance in institutional communications, research outputs,
   admissions decisions, and scholarly works; institutional IP and AI-generated content.]

10. Accessibility and Nondiscrimination
    [Section 504 / ADA accessibility expectations; Title VI and Title IX nondiscrimination
    expectations; bias testing and human review for tools used in admissions, financial
    aid, advising, conduct, and accommodations.]

11. NIST AI RMF Alignment
    [Govern — policy ownership, oversight, accountability.
     Map — context, intended use, populations affected, risk tier.
     Measure — testing, validation, monitoring metrics.
     Manage — risk treatment, incident response, decommissioning.]

12. State and Federal Legal Backdrop
    [Multi-state overlay (TRAIGA, Colorado SB 24-205, NY SHIELD-AI, CA AB 1584 /
    AB 2013 / SB 1001, IL HB 3773); EU AI Act for institutions with EU operations;
    federal FERPA, HIPAA, GLBA, Section 504/ADA, Title VI and Title IX.]

13. Incident Reporting
    [How a suspected misuse, leak, or model failure is reported; escalation path; tie-in
    to the incident response classifier.]

14. Review Cadence and Policy Owner
    [Annual review; triggers for off-cycle update; policy owner and required reviewers
    (CIO, CISO, FERPA officer, general counsel, provost, faculty senate technology
    representative).]
```

## Compliance Notes

- NIST AI Risk Management Framework (AI RMF 1.0) anchors the policy through the Govern, Map, Measure, and Manage functions and the AI RMF Playbook.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — governs entry of any education record, identifiable student information, or directory information into an AI tool. School official exception at 34 C.F.R. § 99.31(a)(1) and studies exception at 34 C.F.R. § 99.31(a)(6) are the most common pathways and both require contractual flow-down.
- HIPAA — 45 C.F.R. Parts 160 and 164 — applies to the student health center and any covered component when PHI is involved.
- GLBA Safeguards Rule — 16 C.F.R. Part 314 — applies to financial aid information through the ED incorporation at 34 C.F.R. § 668.16(m) and Dear Colleague Letter GEN-15-18 and successors.
- Section 504 — 29 U.S.C. § 794; 34 C.F.R. Part 104 — and ADA Title II (42 U.S.C. § 12131 et seq.; 28 C.F.R. Part 35) or Title III (42 U.S.C. § 12181 et seq.; 28 C.F.R. Part 36) require accessibility and nondiscrimination in AI tools.
- Title VI — 42 U.S.C. § 2000d; 34 C.F.R. Part 100 — and Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — require bias controls in admissions, financial aid, advising, conduct, and athletics AI tools.
- HEOA computing provisions — 20 U.S.C. § 1011j (peer-to-peer file sharing) and 17 U.S.C. § 1201 (anti-circumvention) — set the institutional copyright posture that AI tools must respect.
- State AI law overlay — Texas Responsible AI Governance Act (TRAIGA), Colorado SB 24-205, New York SHIELD Act and SHIELD-AI proposals, California AB 1584 (educational AI), AB 2013 (training data transparency), and SB 1001 (bot disclosure), and Illinois HB 3773 (Limit Automated Employment Decisions Act) — cite the applicable statute by name in the Legal Backdrop section.
- EU AI Act applies to institutions enrolling EU students, operating EU campuses, or processing data of EU subjects.
- ED Office of Educational Technology AI guidance — most recent edition — is referenced as guidance not legal mandate.

## Required Reviewers

This skill produces a draft, not a final policy. Required reviewers before adoption: institutional information security officer, FERPA officer, general counsel, provost or chief academic officer, and the faculty governance technology representative. Public institutions should also confirm any open meetings, open records, and state procurement requirements.

## References

- See `references/nist-ai-rmf-crosswalk.md` for the policy section to NIST AI RMF function crosswalk.
- See `references/state-ai-law-overlay.md` for the multi-state AI law citation map.

## Examples

- See `examples/brookmere-ai-aup.md` for a worked example covering faculty, staff, and student use, with classroom defaults and a vendor approval pathway.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
