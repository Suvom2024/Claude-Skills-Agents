# Data Element Overlay Quick Reference

Quick map from common higher education data elements to the regulatory framework that governs them. Use to seed the Authoritative Data Element Map.

## Student Domain

| Data Element | Regulatory Overlay | Typical Authoritative System |
| --- | --- | --- |
| Legal name | FERPA (directory candidate) | SIS |
| Preferred name | FERPA (directory candidate) | SIS |
| Date of birth | FERPA (non-directory) | SIS |
| Student ID (institution-assigned) | FERPA | SIS |
| Social Security Number | FERPA + state PII law | SIS (encrypted) |
| Mailing address | FERPA | SIS |
| Institutional email | FERPA (directory candidate) | IdM / SIS |
| Course enrollment | FERPA | SIS |
| Final grade | FERPA | SIS |
| Transcript | FERPA | SIS |
| LMS engagement data | FERPA | LMS |
| Conduct record | FERPA | Conduct case management |
| Title IX case file | FERPA + Title IX | Title IX case management |
| Disability accommodation | FERPA + Section 504 / ADA | Accessibility services system |
| Health center diagnosis | HIPAA (FERPA exclusion at 20 U.S.C. § 1232g(a)(4)(B)(iv)) | Clinical EHR |
| Counseling notes | HIPAA + state mental health law | Clinical EHR |
| FAFSA data | FERPA + GLBA + IRS DRT terms | Financial aid system |
| Financial aid award | FERPA + GLBA | Financial aid system |
| Loan disbursement | FERPA + GLBA | Financial aid system |

## Employee Domain

| Data Element | Regulatory Overlay | Typical Authoritative System |
| --- | --- | --- |
| Legal name | State employment law | HRIS |
| Social Security Number | IRS + state PII law | HRIS (encrypted) |
| Salary | State open-records (for public institutions) | HRIS |
| Benefits enrollment | HIPAA (group health plan administration) + ERISA | HRIS / benefits administrator |
| I-9 documentation | IRCA / 8 C.F.R. § 274a | HRIS or document management |
| Performance evaluation | State employment law | HRIS / supervisor system |
| Faculty tenure file | State employment law + AAUP best practice | Provost office system |

## Financial Domain

| Data Element | Regulatory Overlay | Typical Authoritative System |
| --- | --- | --- |
| Vendor bank account | State PII law | ERP / AP system |
| Cardholder data | PCI DSS | Payment gateway (institution typically does not store) |
| General ledger | State open-records / GASB / FASB | ERP |
| Endowment investments | UPMIFA + IRS | Investment management system |
| Bond covenants | SEC Rule 15c2-12 | Treasury system |

## Research Domain

| Data Element | Regulatory Overlay | Typical Authoritative System |
| --- | --- | --- |
| Human subjects identifiable data | Common Rule (45 C.F.R. § 46); HIPAA where PHI | Research data enclave / IRB-approved storage |
| Animal subject records | 9 C.F.R. § 1–4; PHS Policy | IACUC system |
| Conflict of interest disclosure | 42 C.F.R. Part 50 Subpart F; 45 C.F.R. Part 94 | COI disclosure system |
| Export-controlled research data | EAR / ITAR | Export-controlled enclave |
| Sponsored project ledger | Uniform Guidance (2 C.F.R. Part 200) | Grants management module of ERP |

## Advancement Domain

| Data Element | Regulatory Overlay | Typical Authoritative System |
| --- | --- | --- |
| Donor name | Institutional policy | Advancement CRM |
| Gift amount and date | IRS § 170(f)(8) | Advancement CRM |
| Pledge schedule | IRS § 170(f)(8) | Advancement CRM |
| Planned gift documentation | IRS + state law | Advancement CRM + planned giving system |
| Prospect research notes | Institutional policy + state privacy law | Advancement CRM |

## IT and Operations

| Data Element | Regulatory Overlay | Typical Authoritative System |
| --- | --- | --- |
| Authentication logs | NIST SP 800-53 AU | IdM / SIEM |
| Network flow logs | NIST SP 800-53 AU | SIEM |
| Endpoint inventory | NIST SP 800-53 CM | EDR / asset management |
| AI tool register | NIST AI RMF | Institutional AI registry |
