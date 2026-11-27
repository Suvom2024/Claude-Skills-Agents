---
name: coppa-ferpa-vendor-review
description: Reviews an ed-tech vendor (including AI tools) against COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312) and FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99), including the school official exception at 34 C.F.R. § 99.31(a)(1) and the COPPA school authorization mechanism. Produces a decision memo with pass / conditional / fail recommendation and the contractual carve-outs needed. Use when the district is evaluating a new ed-tech or AI vendor, renewing a Data Processing Agreement, responding to a teacher tool request, or remediating an audit finding.
---

# COPPA / FERPA Vendor Review

> Reviews an ed-tech vendor against COPPA and FERPA, including AI-specific data uses, and produces a structured decision memo for the records officer, the data privacy officer, and district counsel.

## When to Use

- "A teacher requested we approve [vendor]. Run the COPPA/FERPA review."
- "Renewal review for [vendor] — does the DPA still hold?"
- "Audit finding said our DPA with [vendor] is non-compliant. Review and remediate."
- "An AI vendor is asking to train models on our student data. Review and recommend."
- "We need to vet [vendor] for under-13 use."
- "Subprocessor change notice arrived. Review for compliance."

## Inputs Needed

Required:

- Vendor name and the product or service under review
- Whether the vendor will receive PII from education records
- Whether students under 13 will use the product
- The vendor's current Data Processing Agreement (DPA) or proposed DPA terms
- The vendor's privacy policy and terms of service URLs
- The vendor's published list of subprocessors
- The educational purpose of the tool, in one paragraph
- Whether AI / machine learning is part of the product
- If AI is part of the product: whether the vendor trains models on customer data, and if so under what conditions

Optional:

- The teacher or staff member who requested the tool
- The grade band that will use the tool
- The state(s) of operation for the district (drives state law layer)
- Any audit, breach, or enforcement history of the vendor
- SOC 2 Type II report or equivalent third-party assurance
- The vendor's child-directed status under COPPA

## Process

1. **Determine which laws apply.**
   - FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99) applies when the vendor will receive PII from education records — regardless of student age.
   - COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312) applies when students under 13 will use the product.
   - Both apply for most under-13 ed-tech.
   - State law layers as applicable (e.g., California AB 1584/SOPIPA, NY Ed. Law § 2-d, Texas SB 820, Illinois SOPPA, Colorado SB 24-205).

2. **Test the FERPA school official exception (34 C.F.R. § 99.31(a)(1)).** All four elements must hold:
   - Vendor performs an institutional service or function the district would otherwise use employees for.
   - Vendor is under the direct control of the district with respect to use and maintenance of education records (established in the DPA).
   - Vendor is subject to the FERPA use and re-disclosure requirements of 34 C.F.R. § 99.33(a).
   - The district has a legitimate educational interest in the disclosure.
   Document each element and the evidence for it.

3. **Test the COPPA school authorization mechanism** (regulatory guidance interpreting 16 C.F.R. Part 312 for school-authorized educational use). All six conditions must hold:
   - Service is used solely for school-authorized educational purposes.
   - Operator collects only information needed for the educational service.
   - Operator does not use information for any non-educational commercial purpose (no behavioral advertising, no sale, no profile-building outside the educational service).
   - District has reviewed the operator's privacy practices.
   - District has executed a written agreement with the operator addressing data use, retention, deletion, and parental rights.
   - District can give parents notice of and access to their child's data on request.

4. **Review AI-specific data practices when AI is part of the product.**
   - Model training on customer data — is it disabled by default, opt-in, opt-out, or required?
   - Data retention beyond inference — what is retained, for how long, for what purpose?
   - Cross-customer pooling — is customer data segregated or pooled?
   - Subprocessor disclosure — are AI model providers listed as subprocessors?
   - Output handling — does the vendor retain student-generated outputs, and for what purpose?
   The default acceptable posture: vendor does not train on district student data, or trains only on the district's data for the district's benefit with no cross-district pooling, or anonymizes to the FERPA de-identification standard at 34 C.F.R. § 99.31(b).

5. **Inventory subprocessors.** List each. For each, note jurisdiction, function, and whether the subprocessor receives PII. Flag any subprocessor not under contractual flow-down of FERPA/COPPA obligations.

6. **Review breach and incident commitments.** The DPA must require notice to the district within a defined period (often 24-72 hours) of any confirmed unauthorized access. Cross-reference state breach notification triggers.

7. **Review data return and destruction.** Upon termination, the vendor must delete or return all PII and certify deletion. Verify the certification mechanism.

8. **Apply state law layer.** For each state law the district is subject to, run the additional checks. Some state laws prohibit student data sale outright; some require posting of contracts; some require parent-facing transparency.

9. **Render a recommendation.** Three outcomes:
   - **Pass** — the vendor satisfies federal and state law as proposed. Approve.
   - **Conditional pass** — the vendor satisfies federal and state law subject to specified contractual amendments. List the amendments.
   - **Fail** — the vendor cannot be brought into compliance as proposed. Do not approve.

10. **Route to reviewers.** The decision memo goes to the records officer / data privacy officer and district counsel. Approval is recorded in the Approved AI Tools list (for AI vendors) or the ed-tech vendor inventory.

## Output Format

A decision memo, three to six pages, formatted as:

```
COPPA / FERPA VENDOR REVIEW — DECISION MEMO

Vendor:               [Vendor name]
Product:              [Product name]
Date of review:       [Date]
Reviewer:             [Data Privacy Officer / Records Officer]
Requesting party:     [Staff member / department]
Grade band:           [PreK-5 / 6-8 / 9-12 / staff-only]
Educational purpose:  [One paragraph]

1. APPLICABLE LAW
   - FERPA: [Applies / Does not apply] — reason
   - COPPA: [Applies / Does not apply] — reason
   - State law: [List by name with citation]

2. FERPA SCHOOL OFFICIAL EXCEPTION (34 C.F.R. § 99.31(a)(1))
   - Institutional service: [pass / fail] — evidence
   - Direct control: [pass / fail] — DPA clause reference
   - Use and re-disclosure (§ 99.33(a)): [pass / fail]
   - Legitimate educational interest: [pass / fail]

3. COPPA SCHOOL AUTHORIZATION (if applicable)
   - Educational purpose only: [pass / fail]
   - Data minimization: [pass / fail]
   - No non-educational commercial use: [pass / fail]
   - Privacy practices reviewed: [pass / fail]
   - Written agreement in place: [pass / fail]
   - Parent notice and access: [pass / fail]

4. AI-SPECIFIC PRACTICES (if applicable)
   - Model training on district data: [yes / no / opt-out / opt-in]
   - Cross-customer pooling: [yes / no]
   - Output retention: [details]
   - Subprocessors with PII access: [list]

5. SUBPROCESSORS
   [Table: subprocessor, function, jurisdiction, PII access, flow-down OK]

6. BREACH AND INCIDENT
   - Notification window: [hours]
   - Forensics commitment: [yes / no]
   - Cooperation with district investigation: [yes / no]

7. DATA RETURN AND DESTRUCTION
   - Method: [return / destroy]
   - Certification: [yes / no]
   - Timeline: [days post-termination]

8. STATE LAW LAYER
   [Per applicable state law: pass / fail / conditional]

9. RECOMMENDATION
   [Pass / Conditional Pass / Fail]

   If Conditional Pass — required amendments:
   - [Amendment 1]
   - [Amendment 2]

   If Fail — reason and any alternative path:
   - [Reason]

10. RECOMMENDED RETENTION
    [Approval period — typically 1 year for AI vendors, 3 years for stable
    ed-tech, subject to DPA renewal cycle]

Prepared by:  [DPO / Records Officer name and title]
Reviewed by:  [District counsel signature line]
Date:         [Date]
```

Tone: factual, evidence-based, neutral. Cite the controlling regulation with the full code prefix on every test.

## Compliance Notes

**AI use disclosure — federal context:** The decision memo itself is an internal record. For AI vendors approved through this review, the district's AI Acceptable Use Policy governs family-facing transparency. State AI laws (e.g., Texas TRAIGA, Tex. Bus. & Comm. Code Ch. 552; Colorado SB 24-205; Illinois) may add disclosure or impact-assessment obligations at the point of family-facing AI interaction.

**FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** The school official exception at 34 C.F.R. § 99.31(a)(1) is the lawful basis tested in this review. § 99.33(a) governs re-disclosure. § 99.31(b) governs de-identification. § 99.3 defines "personally identifiable information."

**COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312):** The school authorization mechanism is FTC regulatory guidance applied to operators of online services used for school-authorized educational purposes. It is not a separate provision in 16 C.F.R. Part 312; it is the FTC's interpretation of how the COPPA Rule applies in school settings.

**PPRA (20 U.S.C. § 1232h):** If the vendor's product administers surveys touching the eight protected PPRA areas, parental notification and in some cases opt-in consent applies. Flag in the review.

**State law:** Common entries — California AB 1584 and SOPIPA (Cal. Bus. & Prof. Code § 22584 et seq.); New York Education Law § 2-d and Part 121; Texas SB 820 and Tex. Educ. Code § 32.151 et seq.; Illinois SOPPA (105 ILCS 85/); Connecticut Public Act 16-189 and successors. State AI laws — Texas TRAIGA, Colorado SB 24-205, NY SHIELD-AI, Illinois — layer on AI vendors specifically. State law shifts; track at review time.

**NIST AI Risk Management Framework (NIST AI 100-1):** Applies to the Manage function for ongoing vendor oversight after approval.

**Retention:** Decision memos retained per district records schedule; typically 3-7 years post-termination of the vendor relationship.

## References

- See `references/vendor-review-decision-tree.md` for the federal-law decision tree practitioners run during review.

## Examples

- See `examples/review-readwell-vendor.md` for a worked example: a fictional reading-app vendor proposing to operate under the COPPA school authorization mechanism, reviewed for Pine Ridge ISD.

> **Advisory scaffolding — not legal advice. Review by the data privacy officer / records officer and district counsel required.**

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your district? [Talk to us.](https://whitegloveai.com/contact)*
