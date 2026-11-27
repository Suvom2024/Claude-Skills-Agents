# NIST AI RMF (NIST AI 100-1) Mapped to K-12 District Practice

A practitioner mapping of the four NIST AI Risk Management Framework functions to concrete K-12 district artifacts and responsibilities. Use to align the district AI Acceptable Use Policy and the operating practice behind it.

The NIST AI RMF is a voluntary, sector-neutral framework. Substantial alignment is a safe-harbor element under several state AI laws including Texas TRAIGA (Tex. Bus. & Comm. Code Ch. 552). The four functions — Govern, Map, Measure, Manage — are deliberately ordered with Govern as the outer ring and Map, Measure, Manage as operational functions inside it.

## Govern — accountability, training, lifecycle

The Govern function is about who owns AI in the organization and how decisions get made over time. In a K-12 district:

- **Accountable executive.** Usually the chief technology officer or chief information officer. In smaller districts, the superintendent.
- **Operational owner.** Usually the data privacy officer or the records officer where no DPO exists.
- **AI review committee.** Typically the CTO/CIO, DPO, a curriculum representative, a special education representative, a campus principal, and district counsel as a standing reviewer.
- **Training.** Annual AI literacy training for staff. Some states (e.g., Texas under HB 3512 and related guidance) require AI literacy training for public-sector staff. Track state-specific requirements.
- **Policy lifecycle.** Annual review of the AUP; quarterly review of the approved tool inventory; ad-hoc review on incident.
- **Board reporting.** Annual report to the board on AI use, incidents, and policy adjustments.

## Map — what is in use, by whom, for what, with what data

The Map function is the inventory. It is the function districts most commonly skip and most commonly fail at when audited.

- **Approved AI tool inventory.** Maintained by the technology office. Each entry contains tool name, vendor, purpose, audience (staff/student/vendor), data categories, school official exception or COPPA school authorization status, DPA execution date, review date, expiration date.
- **Tool intake workflow.** Any staff member who wants to use a new AI tool submits a request to the technology office. Requests trigger the ed-tech vendor review process.
- **Shadow IT control.** Browser extensions, personal-account AI tools, and free tier AI products are explicitly addressed in the AUP. They cannot be used with district data without review.
- **Use-case description.** Each tool entry includes a one-paragraph use case the district authorizes. This narrows the surface that the district has to defend if a regulator asks.

## Measure — accuracy, bias, equity, privacy, integrity

The Measure function is the evaluative layer. The district decides what evidence is sufficient before approving a tool and how it samples for ongoing assurance.

- **Pre-approval evaluation.** Bias and equity review using available vendor documentation (model cards, system cards, fairness audits). For high-stakes use cases, an internal pilot before broad approval.
- **Privacy review.** Data flow diagram. Subprocessor inventory. Cross-border transfer review where applicable.
- **Accuracy review.** For tools that generate content used in instruction, sampling of outputs against subject-matter expert review.
- **Academic integrity review.** For student-facing tools, alignment with the student code of conduct and classroom-level teacher discretion.
- **Ongoing sampling.** Quarterly sampling of approved tool outputs by the technology office or AI review committee.

## Manage — controls, incident response, vendor management, retirement

The Manage function is the day-to-day operating layer.

- **Access controls.** SSO, role-based access, least-privilege defaults.
- **Logging.** Where the vendor supports it, audit logging of staff use. Where the vendor does not, the district records the limitation in the tool inventory.
- **Incident response.** Cross-reference the cybersecurity incident classifier. AI-specific incidents include unintended disclosure of PII to an AI tool, AI-output errors affecting a student decision, and bias or discriminatory output incidents.
- **Vendor management.** Annual DPA renewal review. Subprocessor change notice requirement. Incident notification requirement in DPA.
- **Tool retirement.** When a tool is retired, the district directs the vendor to delete or return data and obtains certification of deletion.
- **Family complaint handling.** A public contact for families to ask questions or raise concerns about an AI tool the district is using.

## How the four functions show up in the AUP

The AI Acceptable Use Policy is the single artifact that operationalizes all four functions for staff, students, and vendors. The four functions map to AUP sections:

- Govern → AUP Section 3 (Govern) and Section 14 (Enforcement) and Section 15 (Related Authorities).
- Map → AUP Section 4 (Map) and Section 9 (Vendors and Procurement Gate).
- Measure → AUP Section 10 (Measure) and Section 8 (Students — Academic Integrity).
- Manage → AUP Section 11 (Manage) and Section 12 (Transparency to Families).

## NIST AI RMF profile considerations for education

NIST has published sector profiles, including a Generative AI Profile (NIST AI 600-1). Districts that want to go further than the core RMF can adopt the GenAI Profile in addition. For most districts, alignment with the four core functions is the practical floor.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™.*
