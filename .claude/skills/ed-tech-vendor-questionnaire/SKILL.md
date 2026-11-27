---
name: ed-tech-vendor-questionnaire
description: Drafts the security and data-privacy questionnaire sent to an ed-tech vendor before contract execution or renewal. Covers data inventory, security controls (SOC 2, ISO 27001), incident response, data return and destruction, subprocessors, retention, breach notification, certifications, SBOM where applicable, and AI-specific data uses. Aligned with FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99) and COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312). Use when initiating a new vendor procurement, renewing an existing vendor, responding to a teacher tool request, or remediating an audit finding.
---

# Ed-Tech Vendor Questionnaire Drafter

> Drafts the security and data-privacy questionnaire sent to an ed-tech vendor. Built for chief technology officers, data privacy officers, and procurement staff.

## When to Use

- "Send the security and privacy questionnaire to [vendor]."
- "Renewal questionnaire for [vendor]."
- "Build a vendor questionnaire for an AI-specific tool."
- "Adapt our questionnaire for a free / no-cost vendor."
- "Add SBOM requirements for our infrastructure vendors."
- "Trim the questionnaire for a low-risk classroom tool."

## Inputs Needed

Required:

- Vendor name and product or service under review
- Whether the vendor will receive PII from education records (drives questionnaire depth)
- Whether students under 13 will use the product (drives COPPA-specific items)
- Whether AI is part of the product (drives AI-specific items)
- Risk tier the district has assigned (low / moderate / high) if a tiering system is in use
- Deadline for vendor response

Optional:

- The grade band(s) that will use the product
- The state(s) the district operates in (drives state-law specific items)
- Whether the vendor will integrate with the SIS, LMS, or SSO
- SBOM requirement scope (typically applied to infrastructure and platform vendors, not classroom tools)
- Existing vendor relationship history

## Process

1. **Set the risk tier and questionnaire depth.** A free read-aloud browser extension does not require the same depth as a districtwide SIS replacement. Three tiers:
   - **Low risk** — no PII from education records, no under-13 use, no AI training on district data. Short questionnaire (12-15 items).
   - **Moderate risk** — PII from education records or under-13 use, but no AI training on district data. Standard questionnaire (25-35 items).
   - **High risk** — PII plus AI training on district data, or infrastructure-level access (SIS, identity, network). Full questionnaire (45-60 items) plus SBOM.

2. **Build the section list.**
   - Vendor identification and points of contact
   - Data inventory (what the vendor will collect, why, how long)
   - Lawful basis (FERPA school official exception per 34 C.F.R. § 99.31(a)(1); COPPA school authorization per 15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312)
   - Security controls and certifications (SOC 2 Type II, ISO 27001, FedRAMP where applicable)
   - Encryption (in transit, at rest, key management)
   - Identity and access management (SSO, MFA, role-based access)
   - Subprocessors (full list, jurisdictions, functions, PII access)
   - Incident response (notification window, forensics, cooperation)
   - Data return and destruction (method, certification, timeline)
   - Retention (active and archived)
   - Breach notification (notification window, contact, content)
   - AI-specific items (where AI is in scope)
   - SBOM (where infrastructure scope applies)
   - State-law specific items (added based on district state)

3. **Cite the controlling regulation per question.** Each question carries a one-line citation so the vendor knows the basis. This also strengthens the district's record if a dispute arises.

4. **Define the response format.** Vendor responds in writing with attachments. Yes/no questions require supporting evidence; open-text questions require a specific paragraph length.

5. **Set the deadline and escalation.** Typically 10-15 business days for moderate, 20-30 for high. If the vendor does not respond, the procurement does not advance.

6. **Route to the vendor review process.** Completed questionnaire feeds the COPPA / FERPA vendor review skill, which produces the decision memo.

## Output Format

A single questionnaire document, three to ten pages depending on tier. Standard structure:

```
ED-TECH VENDOR SECURITY AND DATA PRIVACY QUESTIONNAIRE

District:              [District name]
Vendor:                [Vendor name]
Product:               [Product name]
Risk tier:             [Low / Moderate / High]
Date sent:             [Date]
Response deadline:     [Date]
District contact:      [Data Privacy Officer / CTO name and email]

Please respond in writing to each item below. Attach supporting evidence
where requested. Mark "Not Applicable" only where the question does not
apply to your product and explain why.

SECTION 1 — VENDOR IDENTIFICATION
1.1 Legal entity name, headquarters jurisdiction, and tax ID.
1.2 Primary point of contact for this engagement (name, role, email, phone).
1.3 Data protection officer or privacy lead (name, role, email).
1.4 Security contact for incident notification (name, role, email, 24/7
    phone).

SECTION 2 — DATA INVENTORY
2.1 List every data element you will collect, including PII from education
    records (per 34 C.F.R. § 99.3).
2.2 For each element, identify the source (student input, district SIS,
    third party, derived).
2.3 For each element, identify the purpose.
2.4 Retention period for active data and archived data.

SECTION 3 — LAWFUL BASIS
3.1 Do you accept the terms of FERPA's school official exception under
    34 C.F.R. § 99.31(a)(1), including direct control by the district and
    the use and re-disclosure limits at § 99.33(a)? Provide DPA clause
    citation.
3.2 If students under 13 will use the product, do you operate under the
    COPPA school authorization mechanism per 15 U.S.C. § 6501 et seq. and
    16 C.F.R. Part 312? Confirm: (a) educational-purpose-only use,
    (b) data minimization, (c) no non-educational commercial use,
    (d) parental access on district request.

SECTION 4 — SECURITY CERTIFICATIONS
4.1 Current SOC 2 Type II report — attach.
4.2 ISO 27001 certification, if applicable — attach.
4.3 FedRAMP authorization, if applicable — attach.
4.4 Third-party penetration test report from the past 12 months — attach
    or summarize.
4.5 List all in-scope security certifications and audit dates.

SECTION 5 — ENCRYPTION AND KEY MANAGEMENT
5.1 Encryption in transit — protocol and cipher suites.
5.2 Encryption at rest — algorithm and key length.
5.3 Key management — KMS provider and key rotation schedule.
5.4 Tenant isolation — single tenant, isolated multi-tenant, or shared
    multi-tenant. Describe controls.

SECTION 6 — IDENTITY AND ACCESS
6.1 Supported SSO protocols (SAML 2.0, OAuth 2.0/OIDC).
6.2 MFA support and enforcement.
6.3 Role-based access controls — list available roles.
6.4 Audit logging of administrative and user activity. Retention period
    for logs.

SECTION 7 — SUBPROCESSORS
7.1 Full list of subprocessors. For each: legal name, function,
    jurisdiction, whether they receive PII from education records.
7.2 Notification window for subprocessor changes.
7.3 Flow-down of FERPA, COPPA, and state-law obligations to each
    subprocessor — attach template.

SECTION 8 — INCIDENT RESPONSE
8.1 Notification window for confirmed unauthorized access (hours).
8.2 Forensics capability and cooperation commitments.
8.3 Incident response runbook summary or attachment.
8.4 Last incident affecting customers (date, scope, remediation) — or
    confirm none.

SECTION 9 — DATA RETURN AND DESTRUCTION
9.1 Method on termination (return, destroy, or choice of either).
9.2 Timeline post-termination (days).
9.3 Certification of destruction — process and signatory.
9.4 Backup destruction — when backups containing district data are purged.

SECTION 10 — BREACH NOTIFICATION
10.1 Notification window (hours).
10.2 Notification content — confirm includes nature, scope, affected
     population, remediation steps.
10.3 Cooperation with state breach notification obligations of the
     district.

SECTION 11 — AI-SPECIFIC ITEMS (if AI is part of the product)
11.1 Describe each AI feature, the model used, the model provider, and
     whether the model is hosted by you or a subprocessor.
11.2 Do you train models on district student data? If yes, describe the
     scope, opt-out controls, and whether anonymization to the FERPA
     de-identification standard at 34 C.F.R. § 99.31(b) applies.
11.3 Do you pool district data across customers for any purpose?
11.4 Output retention — how long are AI-generated outputs retained and
     for what purpose?
11.5 Bias and fairness testing — describe approach and frequency.
11.6 NIST AI Risk Management Framework (NIST AI 100-1) alignment —
     describe.
11.7 State AI law alignment — describe alignment with Texas TRAIGA
     (Tex. Bus. & Comm. Code Ch. 552), Colorado SB 24-205, NY SHIELD-AI,
     Illinois AI guidance, and California AB 1584/SOPIPA as applicable.

SECTION 12 — SBOM (HIGH-RISK TIER ONLY)
12.1 Provide a Software Bill of Materials in SPDX or CycloneDX format
     for the product and all subprocessor components in scope.
12.2 Process for vulnerability disclosure and remediation.

SECTION 13 — STATE-LAW SPECIFIC ITEMS
[Populated based on district state. Examples:
 - California AB 1584 / SOPIPA: confirm no student data sale; no targeted
   advertising; specific deletion process.
 - NY Education Law § 2-d and Part 121: adopt the district's Parents Bill
   of Rights for Data Privacy and Security.
 - Texas SB 820: confirm cybersecurity framework alignment.
 - Illinois SOPPA: post the contract on the district website per state
   requirement.]

CERTIFICATION
By signing below, the vendor certifies that responses are accurate as of
the date of submission and that material changes will be reported within
30 days.

Vendor representative:  [Name, title, signature, date]
```

Tone: businesslike, neutral, citation-bearing. The questionnaire is the start of a contractual relationship.

## Compliance Notes

**AI use disclosure — federal context:** No federal AI disclosure mandate on the questionnaire itself. The questionnaire's AI section drives whether the resulting contract supports the family-facing disclosure obligations the district owes under state AI laws.

**FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** The questionnaire establishes the factual basis for the FERPA school official exception at 34 C.F.R. § 99.31(a)(1). Direct control, use and re-disclosure limits (§ 99.33(a)), and the data inventory feed the DPA.

**COPPA (15 U.S.C. § 6501 et seq. and 16 C.F.R. Part 312):** For tools used by students under 13, the questionnaire establishes whether the vendor's practices fit the school authorization mechanism.

**PPRA (20 U.S.C. § 1232h):** If the vendor administers surveys touching the eight protected PPRA areas, the questionnaire flags it and triggers parental notice and consent processes.

**State law:** Common entries — California AB 1584 / SOPIPA, NY Education Law § 2-d and Part 121, Texas SB 820, Illinois SOPPA, Colorado SB 24-205. State AI laws — Texas TRAIGA, Colorado, NY SHIELD-AI, Illinois.

**NIST AI Risk Management Framework (NIST AI 100-1):** Section 11.6 invites vendor alignment narrative; the district scores it during the COPPA / FERPA vendor review.

**Retention:** Completed questionnaires retained per district records schedule for the duration of the vendor relationship plus 3-7 years.

## References

- See `references/vendor-review-decision-tree.md` (in the `coppa-ferpa-vendor-review` skill) for the federal-law decision tree the completed questionnaire feeds into.

## Examples

- See `examples/questionnaire-mathpath.md` for a worked example: questionnaire sent to a fictional math-practice platform vendor proposing AI-assisted problem generation.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your district? [Talk to us.](https://whitegloveai.com/contact)*
