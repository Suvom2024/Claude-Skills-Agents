# Example — Brookmere University Tier 1 Account Compromise

A worked example applying the incident response classification framework to a confirmed compromise of a Brookmere financial aid counselor's account with active sessions in the SIS and the financial aid system. Illustrative only.

---

## Incident Triage Summary

**Date detected:** Day 0, 14:08 local
**Detection source:** EDR alert plus anomalous geolocation login
**Initial signals:** Login from a non-Brookmere IP block in another country, two minutes after a phishing email targeting the financial aid office was reported by a peer counselor. Multi-factor authentication was satisfied via a push approval the counselor later confirmed she did not authorize.

## Classification

- **Tier:** 1 — Critical
- **Type:** Account compromise with confirmed access to GLBA-covered customer information and FERPA education records
- **Data classes affected:** FERPA education records, GLBA-covered financial aid customer information
- **Estimated individuals affected:** Pending forensic review; counselor's account had read access to approximately 4,800 active financial aid records

## Response Chain Activation

- **T+0 (14:08):** EDR alert; security operations center contains by forcibly logging out all sessions, disabling the account, and rotating credentials.
- **T+0:15 (14:23):** Incident Response Lead (CISO) declares Tier 1; activates response team.
- **T+1h (15:08):** Response team assembles. Communications Lead, Legal Lead, FERPA Officer, and Cabinet Liaison briefed. Cyber insurance carrier notified per policy.
- **T+4h (18:08):** Forensic preservation of relevant logs. Preliminary scope: counselor's account was active for 47 minutes during the compromise window. Audit log review begins.
- **T+24h (Day 1, 14:08):** First written incident summary distributed.
- **T+72h (Day 3, 14:08):** Containment confirmed; preliminary notification timeline drafted.
- **T+14d:** Decision point on whether the GLBA Safeguards Rule 16 C.F.R. § 314.5 notification threshold (500+ affected) is met based on forensic determination of the records the threat actor actually accessed (vs. records the account had access to).

## Notification Decisions

| Authority | Trigger | Decision |
| --- | --- | --- |
| GLBA Safeguards Rule (16 C.F.R. § 314.5) | 500+ affected | Forensic review will determine whether the threat actor actually accessed 500+ unencrypted records. If yes, notice to the FTC within 30 days. |
| FERPA — Family Policy Compliance Office (34 C.F.R. § 99.67) | Third-party violation | Not triggered — this is a direct institutional incident, not a third-party violation. |
| Department of Education FSA Cybersecurity | Per SAIG agreement | Notice initiated. |
| State breach notification | State of residence of each affected individual | General counsel coordinates state-by-state notice based on forensic results. |
| Affected individuals | Per state law | Pending forensic determination; notice template drafted. |
| Cyber insurance carrier | Per policy | Notice given at T+1h. |
| Cabinet | Internal | Briefed at T+1h; daily updates. |
| Board of Regents | Per institutional risk policy | Brookmere policy requires notice to the board chair for any Tier 1 incident; given at T+24h. |

## NIST CSF 2.0 Respond Function Mapping

- RS.MA (Incident Management) — incident declared, response team assembled
- RS.AN (Incident Analysis) — forensic review in progress
- RS.CO (Reporting and Communication) — communication tree active per framework
- RS.MI (Mitigation) — account disabled, credentials rotated, MFA factor reset

## Recover Function

- RC.RP (Recovery Plan Execution) — restoration of normal counselor workflow within 24 hours with replacement account
- RC.CO (Recovery Communications) — internal status updates daily until resolution

## Post-Incident Review

- Lessons-learned meeting scheduled Day 14
- After-action report due Day 30
- Identified initial control improvements: phishing-resistant MFA (FIDO2) for financial aid staff; tighter behavioral analytics on financial aid system access; refresher phishing training for the financial aid team

## Records Retained

- Incident records retained 7 years per Brookmere records retention schedule
- GLBA Safeguards Rule recordkeeping per 16 C.F.R. § 314.4(i)

---

*Classification is preliminary. Final determination of GLBA notice threshold awaits forensic results. General counsel directs all external notifications.*
