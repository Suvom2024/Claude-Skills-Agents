# Example — Brookmere University System of Record Map

A worked example covering Brookmere's student and financial aid domains in the first iteration of the system of record map. Illustrative only.

---

## Brookmere University — System of Record Map (Iteration 1 — Student and Financial Aid Domains)

**Owner:** Office of the Chief Information Officer, in coordination with the Data Governance Committee
**Initial Reviewers:** CIO, CISO, FERPA Officer (University Registrar), Financial Aid Director, General Counsel
**Effective Date:** Pending Data Governance Committee approval

### A. Domains and Systems in Scope

| Domain | System | Vendor / Type | Functional Area | System Owner |
| --- | --- | --- | --- | --- |
| Student | Brookmere SIS | Vendor SaaS | Registrar | University Registrar |
| Student | Brookmere LMS | Vendor SaaS | Academic Affairs | LMS Administrator (CIO Office) |
| Student | Identity and Access Management | Institutional | IT | Director Identity and Access Management |
| Student | Title IX Case Management | Vendor SaaS | Title IX Office | Title IX Coordinator |
| Student | Accessibility Services Case Management | Vendor SaaS | Accessibility Services | Director Accessibility Services |
| Student | Student Conduct Case Management | Vendor SaaS | Dean of Students | Director Student Conduct |
| Student Health | Clinical EHR | Vendor SaaS | Student Health | Director Student Health |
| Financial Aid | Financial Aid System | Vendor SaaS | Financial Aid | Financial Aid Director |
| Financial Aid | Student Account / Bursar | Module of ERP | Bursar | Bursar |

### B. Authoritative Data Element Map

| Data Element | Authoritative System | System Owner | Data Steward | Classification | Regulatory Overlay |
| --- | --- | --- | --- | --- | --- |
| Legal name (student) | SIS | Registrar | Associate Registrar | Confidential | FERPA (directory candidate) |
| Preferred name | SIS | Registrar | Associate Registrar | Confidential | FERPA (directory candidate) |
| Brookmere ID | SIS | Registrar | Associate Registrar | Confidential | FERPA |
| SSN (student) | SIS (encrypted) | Registrar | Associate Registrar | Restricted | FERPA + state PII law |
| Date of birth | SIS | Registrar | Associate Registrar | Confidential | FERPA |
| Institutional email | IdM | CIO | Director IAM | Internal | FERPA (directory candidate) |
| Address | SIS | Registrar | Associate Registrar | Confidential | FERPA |
| Course enrollment | SIS | Registrar | Associate Registrar | Confidential | FERPA |
| Final grade | SIS | Registrar | Associate Registrar | Confidential | FERPA |
| Transcript | SIS | Registrar | Associate Registrar | Confidential | FERPA |
| LMS engagement | LMS | CIO | LMS Administrator | Confidential | FERPA |
| Disability accommodation | Accessibility Services system | Director Accessibility | Coordinator | Confidential | FERPA + Section 504 / ADA |
| Title IX case file | Title IX case management | Title IX Coordinator | Deputy Coordinator | Restricted | FERPA + Title IX |
| Conduct record | Conduct case management | Dean of Students | Director Conduct | Confidential | FERPA |
| Health center diagnosis | Clinical EHR | Director Student Health | Privacy Officer | Restricted | HIPAA |
| Counseling notes | Clinical EHR | Director Student Health | Privacy Officer | Restricted | HIPAA + state mental health law |
| FAFSA data | Financial Aid System | Financial Aid Director | Associate Director | Restricted | FERPA + GLBA + IRS DRT |
| Tax data on FAFSA | Financial Aid System | Financial Aid Director | Associate Director | Restricted | FERPA + GLBA + IRS DRT |
| Financial aid award | Financial Aid System | Financial Aid Director | Associate Director | Confidential | FERPA + GLBA |
| Loan disbursement | Financial Aid System | Financial Aid Director | Associate Director | Confidential | FERPA + GLBA |
| Student account balance | ERP (Bursar module) | Bursar | Associate Bursar | Confidential | FERPA + GLBA |
| Payment card | Payment gateway (not stored at Brookmere) | Controller | PCI Coordinator | Restricted | PCI DSS |

### C. Regulatory Overlay Summary

- **FERPA (20 U.S.C. § 1232g; 34 C.F.R. Part 99):** SIS, LMS, IdM (directory information), conduct, Title IX, and accessibility services systems all hold education records subject to FERPA.
- **HIPAA (45 C.F.R. Parts 160 and 164):** The Clinical EHR holds PHI. Per the FERPA exclusion at 20 U.S.C. § 1232g(a)(4)(B)(iv), treatment records maintained by the Brookmere Student Health Center are not FERPA "education records"; they are subject to HIPAA when the Student Health Center is operating as a covered entity.
- **GLBA Safeguards Rule (16 C.F.R. Part 314, incorporated at 34 C.F.R. § 668.16(m)):** The Financial Aid System and the ERP Bursar module hold customer information.
- **PCI DSS:** Brookmere does not store cardholder data; the payment gateway tokenizes at point of capture.
- **State law:** Texas, where Brookmere is headquartered, and the home states of out-of-state students. General counsel maintains the breach notification state matrix.

### D. Integration Map

| Source | Target | Direction | Mechanism | Cadence | Data Classes | Encryption | Vendor Flow-Down |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SIS | LMS | One-way | LTI Advantage + API | Real-time | Course rosters, names, emails | TLS 1.3 | Yes — both vendors |
| SIS | Financial Aid System | Two-way | API | Hourly | Enrollment, awards | TLS 1.3 | Yes |
| Financial Aid System | ERP Bursar | One-way | API | Hourly | Award disbursement | TLS 1.3 | Yes |
| IdM | All systems | One-way | SAML 2.0 / OIDC | Real-time | Authentication | TLS 1.3 | Yes |
| Title IX system | SIS | Read-only | Manual export | Ad hoc | Roster lookups | TLS 1.3 | Yes |
| Clinical EHR | None | Isolated | N/A | N/A | PHI | N/A | N/A |
| Accessibility Services system | SIS | Read-only | API | Real-time | Roster lookup | TLS 1.3 | Yes |
| SIS | Advancement CRM | One-way | Nightly file | Nightly | Alumni demographic + degree | SFTP + GPG | Yes |

### E. Open Items and Governance Decisions

- Student email is authoritative in IdM but materially also in SIS; data governance committee to confirm IdM as authoritative and SIS as downstream.
- Demographic data (race, ethnicity) appears in SIS and Financial Aid System; data governance committee to confirm SIS as authoritative.
- Clinical EHR currently has no integration with any other Brookmere system; data governance committee to confirm this is intentional and reaffirm the HIPAA boundary annually.
- Title IX system vendor contract is up for renewal; FERPA flow-down language to be confirmed during renewal.

---

*This is a first iteration. Iterations 2 and 3 will cover the Employee, Research, Advancement, Facilities, Library, and Athletics domains.*
