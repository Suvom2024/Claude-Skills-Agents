---
name: system-of-record-mapper
description: Drafts a system-of-record mapping document for the institution — identifying which system is authoritative for which data element across student, employee, financial, research, and donor domains, with data classification, FERPA/HIPAA/GLBA/PCI overlay, system owners, data stewards, and the integration map. Foundation for FERPA notice updates, breach response readiness, vendor due diligence, and AI use case review. Use when the CIO, CISO, FERPA officer, or data governance committee needs a single document that ties every sensitive data element to a system, an owner, and a steward.
---

# System of Record Mapper

> Structured first draft of the institution's system of record mapping document. Used by the CIO, CISO, FERPA officer, data governance committee, institutional research office, and the cabinet. Output is a tabular and narrative map of authoritative systems and the data elements they own; it is the foundation document for FERPA notice updates, breach response readiness, AI governance review, and vendor due diligence.

## When to Use

- The institution is standing up a data governance program for the first time
- An existing system of record document is more than two years old or has not survived a major system migration
- A new student information system, finance system, advancement system, learning management system, or research information system is being deployed
- An AI use case review needs to confirm authoritative data sources before approval
- Breach response readiness exercises reveal that the institution cannot quickly identify which system owns which data element
- An accreditor, auditor, or insurance underwriter has asked for the institution's data governance posture

This skill produces a structured map. Authoritative system designation, classification, ownership, and stewardship assignments are confirmed by the data governance committee or its equivalent before the map is treated as institutional policy.

## Inputs Needed

Collect before drafting:

1. List of institutional systems by functional domain — student, employee, financial, research, advancement, facilities, library, athletics, IT operations
2. Existing data classification scheme (typically public, internal, confidential, restricted)
3. Functional area leadership — Registrar, Financial Aid Director, HR Director, Controller, CFO, Vice President for Research, Vice President for Advancement, Athletics Director, Director of Student Health
4. Existing integrations — direction of data flow, integration mechanism (SIS-to-LMS bus, ERP-to-financial-aid feed, HR-to-payroll, advancement-to-finance, library-to-SIS for course reserves)
5. Vendor names for each system, contract status, and FERPA/HIPAA/GLBA flow-down status
6. Whether the institution has appointed a Chief Data Officer or equivalent
7. Whether the institution has a current data inventory required under any state law (for example, California or Colorado obligations for institutions with affected residents)

## Process

1. Confirm scope and the systems in scope for the first iteration.
2. Walk through the inputs by domain.
3. Draft the map per the Output Format below.
4. For each data element, identify the authoritative system, the system owner (typically the functional area head), the data steward (typically the operational manager), and the classification.
5. Layer the FERPA, HIPAA, GLBA, and PCI overlay onto each data element.
6. Render the integration map as a list of data flows, each with source, target, mechanism, and the data classes flowing.
7. Note residual ambiguity — data elements that exist in more than one system without a designated source of truth — as governance decisions for the data governance committee.

## Output Format

```
[Institution Name] System of Record Map

A. Domains and Systems
   For each domain — Student, Employee, Financial, Research, Advancement,
   Facilities, Library, Athletics, IT Operations — list the systems in scope,
   the functional area, and the system owner.

B. Authoritative Data Element Map
   Table format:
   | Data Element | Authoritative System | System Owner | Data Steward | Classification | Regulatory Overlay |

   Examples (institution fills with real values):
   - Legal name → SIS → Registrar → Associate Registrar → Confidential → FERPA
   - Social Security Number (student) → SIS (encrypted) → Registrar → Associate Registrar → Restricted → FERPA + state law
   - Date of birth → SIS → Registrar → Associate Registrar → Confidential → FERPA
   - Email (institutional) → IdM → CIO → Director IAM → Internal → FERPA directory if designated
   - Course enrollment → SIS → Registrar → Associate Registrar → Confidential → FERPA
   - Final grade → SIS → Registrar → Associate Registrar → Confidential → FERPA
   - LMS engagement data → LMS → CIO → LMS Administrator → Confidential → FERPA
   - Financial aid award → Financial aid system → Financial Aid Director → Associate Director → Confidential → FERPA + GLBA
   - FAFSA data → Financial aid system → Financial Aid Director → Associate Director → Restricted → FERPA + GLBA
   - Tax data on FAFSA → Financial aid system → Financial Aid Director → Associate Director → Restricted → FERPA + GLBA + IRS DRT terms
   - Health center diagnosis → Clinical EHR → Director Student Health → Privacy Officer → Restricted → HIPAA
   - Disability accommodation → Accessibility services system → Director Accessibility → Coordinator → Confidential → FERPA + ADA / 504
   - Title IX case file → Title IX case management system → Title IX Coordinator → Deputy → Restricted → FERPA + Title IX
   - Employee Social Security Number → HRIS → CHRO → HRIS Manager → Restricted → state law + IRS
   - Donor record → Advancement CRM → VP Advancement → Director Database Services → Confidential → IRS § 170 + institutional policy
   - Research subject identifier → Research data enclave → VP Research → IRB Administrator → Restricted → Common Rule + HIPAA where applicable
   - Cardholder data → Payment gateway (institution does not store) → Controller → PCI Coordinator → Restricted → PCI DSS

C. Regulatory Overlay Summary
   For each regulatory framework, list the data elements in scope and the
   authoritative system holding them.
   - FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — education records by element
   - HIPAA — 45 C.F.R. Parts 160 and 164 — PHI elements
   - GLBA Safeguards Rule — 16 C.F.R. Part 314, incorporated at 34 C.F.R.
     § 668.16(m) — customer financial aid information
   - PCI DSS — payment cards
   - Common Rule — 45 C.F.R. § 46 — human subjects research data
   - Export control — EAR (15 C.F.R. Parts 730–774), ITAR (22 C.F.R. Parts 120–130)
     — controlled research data
   - IRS — § 6103 (tax return information), § 170(f)(8) (charitable
     contribution substantiation)
   - State student data law overlay — for jurisdictions where applicable
   - State breach notification overlay — for jurisdictions where applicable

D. Integration Map
   For each integration:
   - Source system, target system
   - Direction (one-way / two-way)
   - Mechanism (API, SFTP, message bus, ETL, manual export, vendor-managed
     connector)
   - Cadence (real-time, near-real-time, hourly, nightly, weekly)
   - Data classes flowing
   - Encryption in transit
   - FERPA / HIPAA / GLBA flow-down status of any vendor-hosted endpoint

E. Open Items and Governance Decisions
   - Data elements with more than one candidate authoritative system
   - Systems without a current FERPA flow-down on the vendor contract
   - Systems without a current data classification
   - Integrations operating outside the data governance committee's knowledge
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — applies to education records in any authoritative system; "education record" is defined at 34 C.F.R. § 99.3.
- HIPAA — 45 C.F.R. Parts 160 and 164 — applies to PHI held by HIPAA-covered components; clinical records in the student health center are the typical case. FERPA's education record definition excludes "treatment records" maintained by professional health care providers at a postsecondary institution as defined in 20 U.S.C. § 1232g(a)(4)(B)(iv); these are not subject to FERPA disclosure rules but are subject to HIPAA when the provider is a covered entity.
- GLBA Safeguards Rule — 16 C.F.R. Part 314 — applies to customer information in the financial aid system through the ED incorporation at 34 C.F.R. § 668.16(m) and Dear Colleague Letter GEN-15-18 and successors.
- PCI DSS applies to cardholder data wherever stored, transmitted, or processed; institutional best practice is to never store cardholder data on institutional systems.
- Common Rule — 45 C.F.R. § 46 — governs research data on human subjects.
- Export control — 15 C.F.R. Parts 730–774 (EAR) and 22 C.F.R. Parts 120–130 (ITAR) — governs research data in controlled categories.
- NIST SP 800-53 Rev. 5 control families AC (Access Control), AU (Audit and Accountability), CM (Configuration Management), and MP (Media Protection) provide the federal control language institutions apply to authoritative systems.
- The system of record map is foundational for downstream FERPA, GLBA, HIPAA, and AI governance work; downstream work without an accurate map produces inconsistent outcomes.

## Required Reviewers

This skill produces a draft. Required reviewers before adoption: chief information officer, chief information security officer, FERPA officer, HIPAA privacy officer (where applicable), and each functional area head whose data appears in the map. The data governance committee approves the final map.

## References

- See `references/data-element-overlay-quick-reference.md` for a quick reference card mapping common data elements to regulatory frameworks.

## Examples

- See `examples/brookmere-system-of-record-map.md` for a worked example covering the student and financial aid domains for a mid-sized institution.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
