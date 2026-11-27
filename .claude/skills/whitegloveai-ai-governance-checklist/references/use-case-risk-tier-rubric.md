# AI Use Case Risk Tier Rubric

Institutional risk tier rubric for AI use cases. Use during the Map function (NIST AI RMF) to assign a tier; tier determines the depth of review and ongoing monitoring.

## Tier Definitions

### Tier 1 — High Risk

Any one of the following triggers Tier 1:

- The output has a legal or similarly significant effect on an individual (admissions, financial aid, employment, conduct, accommodations, eligibility determinations)
- The use case processes restricted data (HIPAA PHI, export-controlled, GLBA-covered information)
- The use case is identified as high-risk by an applicable law (EU AI Act Annex III categories, Colorado AI Act consequential decisions)
- The use case affects more than 1,000 individuals at the institution

### Tier 2 — Moderate Risk

Any one of the following, none of which trigger Tier 1:

- The output is advisory or a recommendation that informs a human decision affecting individuals
- The use case processes confidential data (FERPA education records below the legal-effect threshold)
- The use case affects between 100 and 1,000 individuals
- The use case is student-facing in coursework, advising, or services

### Tier 3 — Low Risk

- The output is informational only
- The use case processes only internal or public data
- The use case affects fewer than 100 individuals
- The use case is internal productivity (drafting, summarization) with no automated decision

## Recommended Controls by Tier

| Control | Tier 1 | Tier 2 | Tier 3 |
| --- | --- | --- | --- |
| AI Governance Committee approval | Required | Required | Notice with committee chair sign-off |
| Vendor Risk Questionnaire | Full | Full or HECVAT Full | HECVAT Lite |
| FERPA flow-down in contract (where FERPA data is involved) | Required | Required | Required |
| Bias and disparate impact testing | Required, by segment | Required for student-facing | Not required |
| Section 504 / ADA accessibility evaluation | Required | Required | Recommended |
| Human-in-the-loop | Required | Recommended | Optional |
| Periodic review cadence | Quarterly first year, annual thereafter | Annual | Biennial |
| Drift detection | Required | Recommended | Optional |
| Incident response readiness | Required | Required | Required |
| Decommissioning plan | Required | Required | Required |
| State AI law overlay analysis | Required | Required | Required when state law applies to use case category |

## Tier-Specific Notes

- Tier 1 admissions and financial aid use cases trigger careful Title VI / Title IX / Section 504 review and clear documentation that the AI tool does not make the decision unilaterally.
- Tier 1 employment use cases trigger Limit Automated Employment Decisions Act analysis (Illinois HB 3773 framework, applied institutionally as a default regardless of jurisdiction).
- Tier 2 advising use cases trigger faculty governance review.
- Tier 3 internal productivity use cases (for example, drafting assistance for staff) typically do not require committee approval but are still listed on the AI Tool Register.
