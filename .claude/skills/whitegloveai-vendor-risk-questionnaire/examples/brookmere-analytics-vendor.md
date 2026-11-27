# Example — Brookmere University Vendor Risk Questionnaire

A worked example for Brookmere University evaluating an analytics vendor (fictional: "PerseusLearn") that would receive course-level performance data under the studies exception at 34 C.F.R. § 99.31(a)(6). Illustrative only.

---

## Brookmere University — Vendor Risk Questionnaire

**Vendor:** PerseusLearn, Inc.
**Product / service:** Course performance and at-risk-student early-alert analytics
**Engagement type:** New
**Sponsoring functional area:** Office of Institutional Research, in partnership with Academic Affairs
**Data classes in scope:** FERPA education records (course enrollment, midterm grades, attendance, LMS engagement), no HIPAA PHI, no GLBA financial aid data, no PCI

### Section 1 — Company and Engagement

1.1 PerseusLearn, Inc., Delaware corporation, headquartered in Cambridge, MA. Wholly owned subsidiary of PerseusEdu Holdings.
1.2 Founded 2019. 142 higher education customers.
1.3 Key contacts on file with the Office of Institutional Research.
1.4 SaaS, multi-tenant.

### Section 2 — Data Classification and Flow

2.1 Receives FERPA education records.
2.2 Fields: student ID (Brookmere-assigned, non-Social Security), course identifier, term, attendance flag, midterm grade, LMS login frequency, LMS time-on-task by week. No name, no address, no date of birth received.
2.3 Nightly secure file transfer via SFTP.
2.4 PerseusLearn does not further de-identify; Brookmere supplies a one-way hashed student ID.

### Section 3 — FERPA Flow-Down

3.1 PerseusLearn operates under the studies exception at 34 C.F.R. § 99.31(a)(6) for Brookmere's use case (study of factors associated with student persistence).
3.2 Use restricted to the documented purpose.
3.3 No redisclosure without Brookmere's written consent.
3.4 Destruction within 30 days of contract end, with destruction certificate.
3.5 PerseusLearn's only subprocessor (its cloud hosting provider) signs an equivalent flow-down.

### Section 4 — GLBA Safeguards Rule

Not applicable — no GLBA-covered information in scope.

### Section 5 — HIPAA

Not applicable — no PHI in scope.

### Section 6 — Security Controls

6.1 SOC 2 Type II report provided, dated nine months ago, covering twelve months. No qualified opinions.
6.2 ISO 27001 — not certified.
6.3 HECVAT Lite version 2024.1 provided.
6.4 FedRAMP / StateRAMP — not authorized.
6.5 HITRUST — not certified.
6.6 Annual penetration test by a third-party firm; summary letter provided.
6.7 Vulnerability management program: automated scanning weekly, critical patches within 14 days.

### Section 7 — Encryption and Access

7.1 At rest — AES-256, keys managed in the cloud provider's KMS, rotation annual.
7.2 In transit — TLS 1.3 minimum; older protocols disabled.
7.3 SSO via SAML 2.0; MFA required for administrative accounts; password policy meets NIST SP 800-63B.
7.4 Role-based access; least privilege enforced; quarterly access reviews.
7.5 Application logs retained 365 days; security event logs 18 months; audit logs immutable for the retention period.

### Section 8 — Incident Response

8.1 24/7 monitoring; on-call rotation.
8.2 Notification SLA: 24 hours from confirmed incident affecting institutional data.
8.3 Coordination commitment included in master services agreement.
8.4 Post-incident report within 14 days.

### Section 9 — Subprocessors and Data Residency

9.1 One subprocessor: the cloud hosting provider; U.S.-only region.
9.2 30-day notice of subprocessor change with right to object.
9.3 Primary in us-east-1; backup in us-west-2; no disaster recovery outside the United States.
9.4 No cross-border transfer.

### Section 10 — AI and Machine Learning

10.1 Yes. The early-alert flag is produced by a logistic regression model and a gradient-boosted tree ensemble.
10.2 Institutional data is used only for institution-specific model training; not shared across customers; not used to train base models.
10.3 Opt-out is the default for any cross-customer training; PerseusLearn does not perform cross-customer training on identifiable data.
10.4 Human review required: the early-alert flag is shown to faculty advisors; advisors choose whether and how to intervene.
10.5 Bias testing methodology disclosed; results provided quarterly. Brookmere's AI Governance Committee reviewed.
10.6 PerseusLearn provides a written NIST AI RMF alignment statement covering Govern, Map, Measure, and Manage functions.

### Section 11 — Retention and Deletion

11.1 Term data retained for the term plus seven years for longitudinal analysis with Brookmere consent; otherwise deleted at term end plus 90 days.
11.2 Deletion verified by certificate.
11.3 Backups retained 35 days beyond active deletion.

### Section 12 — Contractual and Insurance

12.1 Indemnification per master services agreement, including third-party data privacy claims.
12.2 Cyber insurance: $10M aggregate, breach response, third-party privacy claims.
12.3 Annual right to audit by Brookmere or its designated auditor with 30-day notice.
12.4 SLAs: 99.9% monthly uptime; reporting accuracy commitments; remedies as credits.
12.5 Governing law: Massachusetts.

---

*Reviewers: Chief Information Security Officer, FERPA Officer (University Registrar), General Counsel, AI Governance Committee Chair. Approval pending committee review.*
