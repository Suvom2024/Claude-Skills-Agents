---
name: vendor-risk-questionnaire
description: Drafts a vendor risk questionnaire for a new or renewing vendor handling institutional data — covering data classification, FERPA flow-down, GLBA Safeguards Rule alignment, security controls (SOC 2 Type II, ISO 27001, HECVAT), incident response service-level commitments, subprocessor disclosure, AI and machine learning use, data residency, encryption at rest and in transit, access controls, and retention and deletion. Use when procurement, the CISO, the FERPA officer, or an institutional sponsor is bringing in a new vendor or renewing an existing one and needs a structured questionnaire to drive due diligence and contract language.
---

# Vendor Risk Questionnaire

> Structured first draft of a vendor risk questionnaire for a higher education vendor. Used by procurement, the information security office, the FERPA officer, the privacy officer, and the contracting officer. Output is a questionnaire the institution sends to the vendor; vendor answers drive contract language, security controls, and the AI Governance Committee review where AI or machine learning is involved.

## When to Use

- A department is bringing in a new vendor that will receive institutional data
- An existing vendor is up for contract renewal
- A vendor's contract is materially changing — new data class, new subprocessor, new AI capability
- The institution is responding to a state audit, regional accreditor request, or insurance underwriter requesting evidence of vendor due diligence
- An incident at a peer institution involving the same vendor triggers a re-review

This skill produces a questionnaire and the structure for vendor responses. It does not approve or disapprove the vendor; that is the role of the institutional vendor approval committee, the CISO, and (for FERPA flow-down) the FERPA officer.

## Inputs Needed

Collect before drafting:

1. Vendor name, primary product or service, and engagement type — new, renewal, expansion
2. Data classes the vendor will receive — FERPA education records, HIPAA PHI from the student health center, GLBA-covered financial aid data, PCI cardholder data, donor records, employee data, research data
3. Functional area sponsoring the engagement — registrar, financial aid, student health, advancement, IT, research, athletics, HR, library, communications
4. Estimated record volume and number of institutional users
5. Whether the vendor is hosted on the vendor's infrastructure, a public cloud, or institutional infrastructure
6. Whether the vendor will integrate with the student information system, learning management system, or other system of record
7. Whether the vendor uses AI or machine learning in the product, including any model training on institutional data
8. Geographic scope of the service — U.S. only, North America, global; whether subprocessors are outside the U.S.
9. Existing certifications the vendor has provided to date — SOC 2 Type II, ISO 27001, HECVAT (Higher Education Community Vendor Assessment Toolkit), FedRAMP, StateRAMP, HITRUST

## Process

1. Confirm the engagement scope and data classes.
2. Walk through the inputs.
3. Draft the questionnaire per the Output Format below.
4. Tailor the FERPA, HIPAA, GLBA, and AI sections based on the data classes in scope.
5. Flag any "do not proceed" items — entry of HIPAA PHI or GLBA-covered data into a vendor without an executed business associate agreement or GLBA Safeguards Rule contractual commitment.
6. Close with the institutional review chain.

## Output Format

```
[Institution Name] Vendor Risk Questionnaire
Vendor: [name]
Product / service: [product]
Engagement type: [new / renewal / expansion]
Sponsoring functional area: [name]
Data classes in scope: [list]

Section 1 — Company and Engagement
1.1 Vendor legal name, headquarters, and parent entity
1.2 Year founded and number of higher education customers
1.3 Key contacts — sales, security, legal, privacy, support
1.4 Contract type — SaaS, on-premise, professional services, hybrid

Section 2 — Data Classification and Flow
2.1 Data classes received: FERPA education records, HIPAA PHI, GLBA-covered
    customer information, PCI cardholder data, donor records, employee data,
    research data, public, internal, other
2.2 Sensitive data fields received (free-text response)
2.3 Data ingestion mechanism — integration, file transfer, manual upload
2.4 Whether vendor de-identifies received data and the de-identification method

Section 3 — FERPA Flow-Down
3.1 Acknowledgement that the vendor is a "school official" under
    34 C.F.R. § 99.31(a)(1) (or is operating under the studies exception at
    § 99.31(a)(6) where applicable) and the basis
3.2 Restriction of use to the documented institutional purpose
3.3 Prohibition on redisclosure without institutional written consent
3.4 Destruction or return of education records at contract end
3.5 Subprocessor flow-down of FERPA terms

Section 4 — GLBA Safeguards Rule (if financial aid data in scope)
4.1 Designation of qualified individual responsible for vendor information
    security program per 16 C.F.R. § 314.4(a)
4.2 Risk assessment cadence per 16 C.F.R. § 314.4(b)
4.3 Information security program design per 16 C.F.R. § 314.4(c) — access
    controls, encryption, multi-factor authentication, monitoring, training,
    incident response, third-party oversight
4.4 Incident notification commitment within 30 days of an event affecting 500
    or more individuals consistent with 16 C.F.R. § 314.5

Section 5 — HIPAA (if PHI in scope)
5.1 Business Associate Agreement executed under 45 C.F.R. §§ 164.502(e) and
    164.504(e)
5.2 Subcontractor BAA flow-down
5.3 Minimum necessary standard application

Section 6 — Security Controls
6.1 SOC 2 Type II report (most recent) — provide
6.2 ISO 27001 certification — provide if applicable
6.3 HECVAT (Full or Lite) — provide most recent version
6.4 FedRAMP / StateRAMP authorization, if applicable
6.5 HITRUST CSF certification, if applicable
6.6 Penetration test summary — most recent
6.7 Vulnerability management program description

Section 7 — Encryption and Access
7.1 Encryption at rest — algorithm, key management
7.2 Encryption in transit — protocols, cipher suites
7.3 Authentication — SSO support (SAML, OIDC), MFA, password policy
7.4 Role-based access control and least privilege
7.5 Logging, monitoring, audit retention

Section 8 — Incident Response
8.1 Incident detection and triage processes
8.2 Notification SLA to the institution — hours, channel
8.3 Coordination commitment with institutional incident response
8.4 Lessons-learned and post-incident reporting

Section 9 — Subprocessors and Data Residency
9.1 Current list of subprocessors with function and country of operation
9.2 Subprocessor change notice — days of notice and right to object
9.3 Data residency — primary, backup, disaster recovery sites
9.4 Cross-border transfer mechanism, if applicable

Section 10 — AI and Machine Learning
10.1 Whether the product uses AI or machine learning; describe by feature
10.2 Whether institutional data is used to train models — institution-specific
     or shared
10.3 Opt-out from model training on institutional data
10.4 Human review of automated outputs affecting individuals
10.5 Bias testing and fairness evaluation methodology
10.6 NIST AI RMF alignment statement

Section 11 — Retention and Deletion
11.1 Retention periods by data class
11.2 Deletion verification at contract end
11.3 Backup retention beyond active deletion

Section 12 — Contractual and Insurance
12.1 Indemnification scope
12.2 Cyber insurance — carrier, limits, coverage type
12.3 Right to audit
12.4 Service level agreements and remedies
12.5 Governing law and dispute resolution
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — and the school official exception at § 99.31(a)(1) and studies exception at § 99.31(a)(6) require written flow-down in vendor contracts.
- GLBA Safeguards Rule — 16 C.F.R. Part 314 — applies to vendors handling financial aid information through the ED incorporation at 34 C.F.R. § 668.16(m) and Dear Colleague Letter GEN-15-18 and successors.
- HIPAA — 45 C.F.R. Parts 160 and 164 — Business Associate Agreements under 45 C.F.R. §§ 164.502(e) and 164.504(e) are required for any vendor handling PHI.
- PCI Data Security Standard applies to any vendor handling cardholder data.
- NIST SP 800-53 Rev. 5 and NIST SP 800-171 Rev. 3 are the federal controls families institutions typically cite in contract security exhibits.
- NIST AI Risk Management Framework anchors the AI section of the questionnaire.
- The HECVAT (Higher Education Community Vendor Assessment Toolkit), maintained by EDUCAUSE and Internet2, is the standard higher education vendor security questionnaire and should be cross-referenced where the vendor has completed HECVAT Lite or HECVAT Full.

## Required Reviewers

This skill produces a questionnaire and a framework for evaluating vendor responses. Required reviewers of vendor responses before contract signature: institutional information security officer, FERPA officer (any time education records are in scope), HIPAA privacy officer (any time PHI is in scope), and general counsel.

## References

- See `references/hecvat-cross-reference.md` for a crosswalk of this questionnaire to HECVAT sections and the relevant federal control families.

## Examples

- See `examples/brookmere-analytics-vendor.md` for a worked example covering an analytics vendor receiving de-identified course performance data under the studies exception.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
