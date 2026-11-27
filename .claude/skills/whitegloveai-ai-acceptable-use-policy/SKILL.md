---
name: ai-acceptable-use-policy
description: Drafts a district AI Acceptable Use Policy (AUP) covering staff, students, and vendors. Structured against the NIST AI Risk Management Framework (NIST AI 100-1) functions of Govern, Map, Measure, and Manage. Addresses FERPA-protected student data input restrictions (20 U.S.C. § 1232g and 34 C.F.R. Part 99), classroom guidance, academic integrity, vendor procurement gating, and family transparency. Use when the district is adopting its first AI policy, refreshing an existing AUP, or aligning policy with state AI laws (Texas TRAIGA, NY SHIELD-AI, California AB 1584/SOPIPA, Colorado, Illinois).
---

# AI Acceptable Use Policy Drafter

> Drafts a complete, NIST AI RMF-aligned AI Acceptable Use Policy for staff, students, and vendors. Built for chief technology officers, data privacy officers, superintendents, and the board policy committee.

## When to Use

- "Draft our district AI acceptable use policy."
- "We need an AI AUP for staff and students before fall."
- "Our AUP doesn't cover AI. Add an AI addendum."
- "Refresh our AI policy to align with NIST AI RMF."
- "Draft the AI vendor procurement section for board adoption."
- "Build an AI classroom guidance section for the student handbook."

## Inputs Needed

Required:

- District name and grade levels served (PreK-12 / K-8 / 9-12 / specific configuration)
- Whether the policy is for staff, students, vendors, or all three
- The state the district operates in (governs which state AI law layer to reference)
- Whether the district has an existing technology AUP the policy will sit alongside or replace
- The reviewer of record (typically chief technology officer or data privacy officer)
- Effective date and board adoption schedule
- Known AI tools already in use in the district (if any)

Optional:

- Existing data governance or privacy framework references
- Cybersecurity insurance carrier AI-use requirements
- State education agency guidance the district intends to track
- Vendor agreements already approved that the AUP must not break
- Translation needs for family-facing summary

## Process

1. **Anchor the policy to NIST AI 100-1.** The four NIST AI RMF functions structure the policy:
   - **Govern** — who owns AI in the district, accountability, training, policy lifecycle.
   - **Map** — what AI tools are in use, by whom, for what purpose, with what data.
   - **Measure** — how the district evaluates AI use for accuracy, bias, equity, privacy harm, academic integrity impact.
   - **Manage** — ongoing controls, incident response, vendor management, revocation, renewal.

2. **Identify the three audiences.** Staff, students, and vendors each have distinct permitted/prohibited use lists. A single document can hold all three with clearly labeled sections, or the district can split into AUP-Staff, AUP-Students, AUP-Vendors with shared definitions.

3. **Define FERPA-protected inputs explicitly.** Personally identifiable information from education records under 20 U.S.C. § 1232g and 34 C.F.R. Part 99 must not be entered into AI tools that have not been reviewed under the school official exception at 34 C.F.R. § 99.31(a)(1) or otherwise authorized. Name the categories explicitly: student names, ID numbers, disciplinary records, IEP/504 content, grades, attendance, evaluation data, behavioral data, family contact information.

4. **Set permitted and prohibited uses by role.**
   - Staff: lesson planning, draft generation, translation, accessibility, professional learning — with FERPA inputs restricted to district-reviewed tools.
   - Students: by grade band, with classroom-level teacher authorization. Reference COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312) for tools used by students under 13.
   - Vendors: only through the procurement gate (the vendor review process the district uses for ed-tech).

5. **Address academic integrity for students.** Distinguish authorized AI use (cited, with teacher direction) from unauthorized use (substitution for the student's own work). The policy should give teachers latitude to set classroom-specific rules and align with the student code of conduct.

6. **Address bias and equity.** Require human review of AI output before any decision affecting a student, family, or staff member. Prohibit AI as the sole basis for high-stakes decisions (placement, discipline, eligibility, grading, hiring). This aligns with NIST AI RMF Measure and Manage and with state AI laws that restrict "automated decision systems" in education.

7. **Insert the vendor procurement gate.** No AI tool — including free or browser-extension tools — may be used with district data until reviewed under the district ed-tech vendor review process. Reference the COPPA school authorization mechanism, the FERPA school official exception at 34 C.F.R. § 99.31(a)(1), and any state law (e.g., California AB 1584/SOPIPA, Texas SB 820, NY Ed. Law § 2-d) the district is subject to.

8. **Transparency to families.** The policy should commit the district to publishing the list of approved AI tools, the purposes, and a parent contact for questions. Where state law requires (e.g., Texas TRAIGA for citizen-facing AI interactions effective Jan 1, 2026), add disclosure language at the point of family-facing AI interaction.

9. **Reference state AI laws by name without locking the policy to one state.** Use a "Applicable State Law" section the district can populate. Common entries: Texas TRAIGA (Tex. Bus. & Comm. Code Ch. 552), NY SHIELD-AI, California AB 1584/SOPIPA, Colorado SB 24-205, Illinois HB 3563 / AI in education guidance. State AI laws shift; instructions stay framework-agnostic.

10. **Close with policy lifecycle.** Annual review, incident response trigger (cross-reference the cybersecurity incident classifier), and revocation authority.

## Output Format

A single board-adoptable policy document, eight to fourteen pages depending on audience scope. Structure:

```
DISTRICT AI ACCEPTABLE USE POLICY

Policy Number: [TBD]
Effective Date: [Date]
Reviewer of Record: [Chief Technology Officer / Data Privacy Officer]
Board Adoption: [Date]
Aligned to: NIST AI Risk Management Framework (NIST AI 100-1)

1. PURPOSE AND SCOPE
   - Why the district has an AI policy
   - Who it applies to (staff, students, vendors, contractors, volunteers)
   - Relationship to existing technology AUP

2. DEFINITIONS
   - "Artificial intelligence"
   - "Generative AI"
   - "Automated decision system"
   - "Approved AI tool"
   - "Personally identifiable information (PII) from education records" — cross-reference 34 C.F.R. § 99.3
   - "High-stakes decision"

3. GOVERN (NIST AI RMF)
   - Policy owner and accountable executive
   - AI review committee composition
   - Required staff training (cite state-specific AI literacy requirement if applicable)
   - Policy lifecycle and annual review

4. MAP (NIST AI RMF)
   - Inventory of approved AI tools — maintained by the technology office
   - Inventory update cadence
   - Required disclosure when a new AI tool is requested

5. STAFF — PERMITTED USES
   - Lesson planning, translation, accessibility, draft generation
   - Use with non-PII data without restriction
   - Use with FERPA-protected PII only in district-reviewed tools

6. STAFF — PROHIBITED USES
   - Inputting FERPA-protected PII into unreviewed tools
   - Using AI as the sole basis for high-stakes decisions
   - Bypassing the procurement gate
   - Personal-account use for district work

7. STUDENTS — PERMITTED USES (BY GRADE BAND)
   - PreK-5, 6-8, 9-12 differentiation
   - Teacher-authorized classroom use
   - COPPA-compliant tools only for students under 13

8. STUDENTS — PROHIBITED USES AND ACADEMIC INTEGRITY
   - Substitution for the student's own work without authorization
   - Use in assessment unless explicitly permitted by the teacher
   - Cross-reference student code of conduct

9. VENDORS AND PROCUREMENT GATE
   - No AI tool used with district data without vendor review
   - COPPA school authorization mechanism (16 C.F.R. Part 312)
   - FERPA school official exception (34 C.F.R. § 99.31(a)(1))
   - Data processing agreement requirement
   - Subprocessor disclosure

10. MEASURE (NIST AI RMF)
    - Accuracy and bias review before tool approval
    - Equity impact analysis
    - Sampling of staff and student outputs for human review

11. MANAGE (NIST AI RMF)
    - Incident response trigger (cross-reference incident classifier)
    - Tool retirement procedure
    - Renewal review
    - Family complaint and inquiry handling

12. TRANSPARENCY TO FAMILIES
    - Public approved-tool list
    - Parent contact for inquiries
    - State law disclosure where required

13. APPLICABLE STATE LAW
    - Populated based on district state
    - Common entries: Texas TRAIGA, NY SHIELD-AI, California AB 1584/SOPIPA, Colorado, Illinois
    - State AI laws shift; reviewed annually

14. ENFORCEMENT
    - Staff: progressive discipline per HR policy
    - Students: per student code of conduct
    - Vendors: per contract termination clause

15. RELATED POLICIES AND AUTHORITIES
    - District technology AUP
    - FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99)
    - COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312)
    - PPRA (20 U.S.C. § 1232h)
    - CIPA (47 U.S.C. § 254(h)(5)) where applicable
    - NIST AI 100-1
```

Tone: board-adoptable, plain-language, jurisdiction-agnostic. Avoid jargon. Cite controlling federal authority with the full code prefix on every reference.

## Compliance Notes

**AI use disclosure — federal context:** No single federal AI-use disclosure mandate yet applies to K-12 districts. State law often does. Texas TRAIGA (Tex. Bus. & Comm. Code Ch. 552) requires disclosure to consumers in a "consumer" AI interaction effective Jan 1, 2026. NY SHIELD-AI, California AB 1584/SOPIPA, Colorado SB 24-205, and Illinois have varying student-data and automated-decision provisions. The policy template surfaces a state-law section the district populates.

**FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** The school official exception at 34 C.F.R. § 99.31(a)(1) is the primary lawful basis for an AI vendor to receive PII from education records on behalf of the district. The AUP must require that any AI tool receiving such data be reviewed under that exception.

**COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312):** For AI tools used by students under 13, the district acts under the COPPA school authorization mechanism when it has reviewed the vendor's data practices, signed a data processing agreement, and authorized the tool for educational purposes on behalf of parents. The AUP must document this for tools serving under-13 students.

**PPRA (20 U.S.C. § 1232h):** Any AI tool that conducts surveys touching the eight protected PPRA areas requires parental notification and, in some cases, opt-in consent. The AUP should cross-reference.

**CIPA (47 U.S.C. § 254(h)(5)):** For districts receiving E-Rate funding, internet safety policy obligations interact with student AI use. The AUP should reference the district CIPA policy.

**NIST AI Risk Management Framework (NIST AI 100-1):** Substantial alignment with NIST AI RMF is a safe-harbor element under several state AI laws including Texas TRAIGA. The policy is structured against the four NIST AI RMF functions (Govern, Map, Measure, Manage).

**Retention:** Adopted policy retained per board policy schedule; AI tool inventory retained per district records schedule.

## References

- See `references/coppa-ferpa-crosswalk.md` for the COPPA / FERPA crosswalk applied to AI vendors.
- See `references/nist-ai-rmf-k12-mapping.md` for the NIST AI RMF function-by-function mapping to K-12 district practice.

## Examples

- See `examples/pine-ridge-isd-ai-aup.md` for a worked example: Pine Ridge ISD AI Acceptable Use Policy v1.0, full draft covering staff, students, and vendors.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your district? [Talk to us.](https://whitegloveai.com/contact)*
