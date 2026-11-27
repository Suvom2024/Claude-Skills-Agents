---
name: incident-response-classifier
description: Drafts the institution's incident response classification framework — severity tiers, incident types (account compromise, data exfiltration, ransomware, phishing, FERPA disclosure, GLBA-covered data exposure, ransomware involving research data), notification triggers under FERPA, the GLBA Safeguards Rule, state breach notification laws, Office for Civil Rights notification for Title IX-adjacent incidents, and contract notification obligations, and the institutional response chain. Anchored to NIST Cybersecurity Framework 2.0 Respond function. Use when the CISO, CIO, or institutional emergency response committee needs a structured classification framework that drives notification timing, escalation, and post-incident review.
---

# Incident Response Classifier

> Structured first draft of the institution's incident response classification framework. Used by the CISO, CIO, information security incident response team, FERPA officer, HIPAA privacy officer, general counsel, and the institutional emergency response committee. Output is the classification framework that drives severity assignment, notification timing, escalation chain, and post-incident review.

## When to Use

- The institution is adopting its first incident response classification framework
- An existing framework is up for review or has been overtaken by a new regulatory obligation (for example, the FTC Safeguards Rule 30-day notification under 16 C.F.R. § 314.5)
- A material incident has exposed a gap in the existing framework
- A new system or data class — a new SIS, a new clinical system in the student health center, a new research data enclave — has come online and triggers a framework update
- A cyber insurance underwriter or regional accreditor has requested the institution's classification framework

This skill produces a framework, not an incident determination. Specific incident classification, severity assignment, and notification decisions are made by the institutional incident response team and, where the framework requires, by general counsel.

## Inputs Needed

Collect before drafting:

1. Existing severity tiers, if any (most institutions use four or five tiers)
2. Existing incident response roles — CISO, IR lead, deputy, communications lead, legal lead, FERPA officer, HIPAA privacy officer, research integrity officer
3. The data classes processed by the institution — FERPA education records, HIPAA PHI, GLBA-covered customer information, PCI, Controlled Unclassified Information (CUI), export-controlled data, donor records
4. State breach notification law of the state where the institution is headquartered, plus states where significant numbers of students reside
5. Contractual notification obligations — sponsor agreements (NIH, NSF, DOD, DOE), data use agreements, master services agreements with vendors
6. Insurance carrier notification expectations
7. Existing escalation and on-call rotation
8. Communication channels — internal status page, mass notification system, public information office

## Process

1. Confirm scope.
2. Walk through the inputs.
3. Draft the framework per the Output Format below, anchored to the NIST Cybersecurity Framework 2.0 Respond function (Incident Management, Incident Analysis, Incident Response Reporting and Communication, Incident Mitigation).
4. Tailor incident types to the institution's data classes.
5. State notification triggers by data class — FERPA (no federal-rule mandated notification timeline, but state breach laws apply), GLBA (16 C.F.R. § 314.5 — within 30 days of an event affecting 500 or more individuals), HIPAA (45 C.F.R. § 164.408 — within 60 days; or 60 days from end of calendar year for events under 500 affected), state breach laws (varies — 30, 45, or 60 days typical), Department of Education Federal Student Aid Cybersecurity Compliance reporting obligations.
6. Include the institutional response chain with role names and time targets.
7. Close with the post-incident review and recordkeeping section.

## Output Format

```
[Institution Name] Incident Response Classification Framework

1. Purpose and Scope
   [Statement of purpose; scope across institutional systems and data.]

2. Severity Tiers
   Tier 1 — Critical: Active compromise of a system of record, ransomware
     encrypting institutional data, exfiltration of FERPA records of 500+
     students, GLBA event affecting 500+ individuals, HIPAA breach of 500+
     individuals, or any incident requiring public communication.
   Tier 2 — High: Confirmed compromise of an account with elevated privileges,
     malware on a system handling sensitive data, FERPA disclosure to a
     single unauthorized party with material impact, GLBA event affecting
     fewer than 500 individuals.
   Tier 3 — Moderate: Phishing successful against a single user without
     downstream impact, lost or stolen unencrypted device with no confirmed
     access, isolated policy violation.
   Tier 4 — Low: Suspected phishing reported and contained, scanning,
     reconnaissance, or other activity without breach.

3. Incident Types
   - Account compromise (faculty, staff, student, service account, privileged)
   - Phishing — credential harvesting, business email compromise
   - Malware and ransomware
   - Data exfiltration
   - FERPA disclosure incident — unauthorized release of education records
   - GLBA-covered data exposure — financial aid customer information
   - HIPAA breach — student health center
   - Research data exposure — including CUI and export-controlled
   - System availability event — denial of service, outage with security
     implication
   - Physical security incident with information security implication
   - Insider threat — malicious or negligent

4. Notification Triggers
   FERPA: FERPA does not impose a federal notification timeline, but the
     Family Policy Compliance Office is notified under 34 C.F.R. § 99.67
     where a third-party violation results in loss of access. State breach
     notification laws apply when education records contain elements
     covered by the state law's PII definition.
   GLBA Safeguards Rule: 16 C.F.R. § 314.5 — notice to the FTC within 30
     days of an event affecting the unencrypted customer information of 500
     or more consumers.
   ED FSA Cybersecurity Compliance: notification of incidents per Department
     of Education guidance and the Student Aid Internet Gateway agreement.
   HIPAA: 45 C.F.R. §§ 164.404–164.414 — notify affected individuals within
     60 days; notify HHS within 60 days for 500+ events, annually for smaller
     events; media notice for 500+ events in a state.
   State breach notification: state law of every affected resident; common
     thresholds and timelines are 30 to 60 days.
   Office for Civil Rights: notification for incidents involving
     Title IX or Section 504 / ADA records under applicable OCR guidance.
   Contractual: sponsor notification per award terms; vendor and customer
     notification per master services agreements; insurance carrier
     notification per cyber insurance terms.

5. Response Roles
   - Incident Response Lead (CISO or designee)
   - Communications Lead
   - Legal Lead (general counsel)
   - FERPA Officer
   - HIPAA Privacy Officer (for incidents in the student health center)
   - Research Integrity Officer (for research data)
   - Cabinet Liaison
   - External Communications (public information officer)

6. Response Chain and Time Targets
   T+0: Detect and triage; assign initial severity.
   T+1h (Tier 1) or T+4h (Tier 2): Activate response team; notify the cabinet
     liaison.
   T+24h: First written incident summary distributed to the response team.
   T+72h: Containment status report; preliminary notification timeline.
   T+30d: GLBA Safeguards notification window closes (if applicable).
   T+60d: HIPAA notification window closes (if applicable).

7. NIST CSF 2.0 Respond Function Alignment
   RS.MA — Incident Management
   RS.AN — Incident Analysis
   RS.CO — Incident Response Reporting and Communication
   RS.MI — Incident Mitigation
   (Plus Recover function: RC.RP — Recovery Plan Execution; RC.CO — Recovery
   Communications.)

8. Post-Incident Review
   - Lessons-learned meeting within 14 days of resolution
   - Written after-action report within 30 days
   - Control improvements tracked to closure
   - Reporting to cabinet and, where applicable, the board

9. Recordkeeping
   - Incident records retained per institutional records retention schedule;
     minimum five years for incidents triggering regulatory notification.
   - GLBA Safeguards Rule recordkeeping per 16 C.F.R. § 314.4(i).
```

## Compliance Notes

- NIST Cybersecurity Framework 2.0 — Respond function (RS.MA, RS.AN, RS.CO, RS.MI) and Recover function (RC.RP, RC.CO) — anchors the framework.
- NIST SP 800-61 Rev. 2 (Computer Security Incident Handling Guide) and the forthcoming Rev. 3 are the underlying federal control basis.
- GLBA Safeguards Rule — 16 C.F.R. Part 314 — applies through the ED incorporation at 34 C.F.R. § 668.16(m) and includes the 30-day notification rule at 16 C.F.R. § 314.5.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — does not impose a federal breach notification timeline, but 34 C.F.R. § 99.67 governs Department of Education enforcement against third parties, and disclosures under § 99.32 must be logged.
- HIPAA breach notification — 45 C.F.R. §§ 164.404 – 164.414 — applies to the student health center and other HIPAA-covered components.
- State breach notification laws apply state by state and overlay the federal regime.
- Department of Education FSA cybersecurity expectations — Dear Colleague Letter GEN-15-18 and successors — set institutional expectations for incident response readiness and reporting.
- NIST AI Risk Management Framework — the Manage function covers AI-system-specific incident response; AI-related incidents are classified under the same framework with the AI dimension noted.

## Required Reviewers

This skill produces a framework draft. Required reviewers before adoption: chief information security officer, FERPA officer, HIPAA privacy officer (where applicable), general counsel, and the cabinet member responsible for risk. Public institutions should also confirm with state agencies handling state cybersecurity oversight.

## References

- See `references/notification-triggers-by-data-class.md` for a quick reference card mapping incident types to notification obligations.

## Examples

- See `examples/brookmere-tier1-account-compromise.md` for a worked example showing how a Tier 1 account compromise involving a financial aid counselor's account is classified and routed.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
