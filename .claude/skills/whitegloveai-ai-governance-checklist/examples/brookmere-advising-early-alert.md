# Example — Brookmere University AI Governance Checklist

A worked example applying the checklist to a faculty advising early-alert AI use case at Brookmere University. The vendor is the same fictional analytics vendor introduced in the Vendor Risk Questionnaire example. Illustrative only.

---

## Brookmere University — AI Governance Checklist

**Use case:** Faculty Advising Early-Alert Flags (PerseusLearn)
**Sponsor:** Office of Institutional Research and the Office of the Provost
**Executive sponsor:** Vice Provost for Student Success
**Date:** 2026-05-10

### Section 1 — Govern

| # | Item | Status |
| --- | --- | --- |
| 1.1 | Listed on the institutional AI Tool Register | Pending listing on approval |
| 1.2 | AI Use Case Intake Form signed by sponsor | Complete |
| 1.3 | AI Governance Committee review scheduled | Scheduled for 2026-05-24 |
| 1.4 | Aligned with Brookmere AI Acceptable Use Policy | Yes — Sections 6 (Classroom) and 8 (Workplace) |
| 1.5 | Policy decision points | Confirm faculty discretion to disregard a flag; document that the flag is advisory only |

### Section 2 — Map

| # | Item | Status |
| --- | --- | --- |
| 2.1 | Plain-language description | The tool produces a weekly "at-risk" flag visible to academic advisors for undergraduates in 100- and 200-level courses, based on midterm grades, attendance, and LMS engagement. Faculty advisors review the flag and decide whether and how to outreach. |
| 2.2 | Decision type | Advisory recommendation; not an automated decision with legal effect |
| 2.3 | Data classes | FERPA education records (course enrollment, midterm grades, attendance, LMS engagement) |
| 2.4 | Authoritative source systems | SIS for enrollment, grades, attendance; LMS for engagement |
| 2.5 | Risk tier | Tier 2 — Moderate (advisory output; student-facing through advisor; affects more than 100 individuals) |
| 2.6 | Stakeholders | Sponsor; CIO; CISO; FERPA Officer (Registrar); Accessibility Officer; Section 504 Coordinator; Faculty Senate Technology Committee; Student Government academic affairs liaison |
| 2.7 | Not on prohibited use list | Confirmed — advisory only, no employment / admissions / conduct / accommodation decisions |

### Section 3 — Measure

| # | Item | Status |
| --- | --- | --- |
| 3.1 | Vendor Risk Questionnaire | Complete |
| 3.2 | SOC 2 Type II | On file (nine months old; no qualified opinions) |
| 3.3 | NIST AI RMF alignment statement | Provided |
| 3.4 | Bias testing by segment | Vendor provided quarterly bias testing report covering race, ethnicity, gender, first-generation status, Pell-eligibility, and disability accommodation flag. Brookmere Office of Institutional Research will re-run on Brookmere data after first full term. |
| 3.5 | Accessibility evaluation | Section 504 / ADA Title III review complete; advisor-facing UI meets WCAG 2.1 AA |
| 3.6 | Validation | Vendor validation against the documented use case is reviewed; Brookmere will validate against its own data after term 1 |
| 3.7 | Human-in-the-loop | Yes — advisor decides whether and how to act on the flag |

### Section 4 — Manage

| # | Item | Status |
| --- | --- | --- |
| 4.1 | Monitoring plan | Monthly review by Office of Institutional Research; quarterly committee report |
| 4.2 | Drift detection | Term-over-term comparison of flag prevalence and outcome distribution by segment |
| 4.3 | Incident response | Tie-in to Brookmere Incident Response Classifier; vendor SLA 24 hours |
| 4.4 | Decommissioning plan | Destruction certificate within 30 days of contract end; advisor training on transition |
| 4.5 | Contract review cadence | Annual; first review nine months post-launch |
| 4.6 | Audit trail | Brookmere retains advisor view logs and flag-by-student history for seven years per records retention schedule |

### Section 5 — Regulatory Overlay

| # | Authority | Applicability and Pathway |
| --- | --- | --- |
| 5.1 | FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 | Applicable. Pathway: studies exception at 34 C.F.R. § 99.31(a)(6); written agreement executed. |
| 5.2 | HIPAA — 45 C.F.R. Parts 160 and 164 | Not applicable. No PHI in scope. |
| 5.3 | GLBA Safeguards Rule — 16 C.F.R. Part 314 (incorporated at 34 C.F.R. § 668.16(m)) | Not applicable. No financial aid information in scope. |
| 5.4 | Section 504 — 29 U.S.C. § 794; 34 C.F.R. Part 104 | Applicable. Accessibility review complete. Disparate impact monitored. |
| 5.5 | ADA Title III — 42 U.S.C. § 12181 et seq.; 28 C.F.R. Part 36 | Applicable (Brookmere is a private institution). |
| 5.6 | Title VI — 42 U.S.C. § 2000d; 34 C.F.R. Part 100 | Applicable. Disparate impact monitored. |
| 5.7 | Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 | Applicable. Disparate impact monitored. |
| 5.8 | State AI law overlay | Texas (TRAIGA) — Brookmere headquartered in Texas; education governance baseline applies. Colorado — for Colorado-resident students; advisory output is not a consequential decision under SB 24-205, but document the analysis. New York — SHIELD Act baseline applies for any NY-resident student data. California — no AB 1584 trigger (no K-12 dual enrollment for this use case). |
| 5.9 | EU AI Act | Not applicable — use case does not affect EU subjects in this iteration. |
| 5.10 | Sponsor terms | Not applicable — internal funding. |

### Section 6 — Recommendation

| # | Item | Value |
| --- | --- | --- |
| 6.1 | Recommendation | Approve with Conditions |
| 6.2 | Conditions | (a) Brookmere Office of Institutional Research re-runs bias testing on Brookmere data after term 1 and reports back to the committee. (b) Faculty senate confirms the policy that the advisor flag is advisory only and that advisors retain discretion. (c) Annual contract review confirms FERPA studies-exception agreement remains in force. |
| 6.3 | Outstanding items | None blocking; conditions above tracked. |
| 6.4 | Next review | 2027-02-15 (post-term-1 validation review) |

### Section 7 — Signatories

- Vice Provost for Student Success (sponsoring executive)
- Chief Information Officer
- Chief Information Security Officer
- University Registrar (FERPA Officer)
- Director of Accessibility Services (Section 504 Coordinator)
- General Counsel
- AI Governance Committee Chair

---

*Pending committee vote on 2026-05-24. This checklist is the approval record on file.*
