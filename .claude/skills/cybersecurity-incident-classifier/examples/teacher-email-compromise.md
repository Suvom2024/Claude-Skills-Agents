# Example — Classification of a Teacher Email Account Compromise

> Pine Ridge ISD. A 5th-grade teacher at Aurora Heights Elementary, Mr. Eric Hwang, clicked a phishing link on May 12, 2026 and entered Google Workspace credentials. The attacker logged in 18 minutes later, set an inbox forwarding rule, and accessed the mailbox for 41 minutes before SOC tooling triggered an alert. The account was disabled and rotated. Mr. Hwang teaches one self-contained class of 22 students. His mailbox contained parent-teacher email threads and a grade-tracking spreadsheet for the current quarter. CTO: Maria Delgado. Classifier: Aisha Carter, DPO.

---

```
CYBERSECURITY INCIDENT CLASSIFICATION

Incident ID:            PR-2026-0512-01
Date / time detected:   May 12, 2026, 14:47 CT
Detection method:       Google Workspace anomaly alert (impossible-travel
                        login from Eastern Europe IP)
Classifier:             Aisha Carter, Data Privacy Officer
Date of classification: May 12, 2026, 16:30 CT

1. INCIDENT SUMMARY
   A 5th-grade teacher at Aurora Heights Elementary clicked a phishing
   link at 14:08 CT on May 12, 2026 and entered Google Workspace
   credentials on a spoofed login page. An external actor logged in at
   14:26 CT, configured an inbox-forwarding rule to an external Gmail
   address, and accessed mailbox contents until 15:07 CT when the SOC
   disabled the account. No other district systems show unauthorized
   access. Investigation is ongoing to determine which messages were
   read or exfiltrated.

2. SYSTEMS AFFECTED
   - Google Workspace mailbox for one teacher (Aurora Heights Elementary)
   - No SIS, LMS, identity directory, or file-storage access observed
   - Grant-funded systems: not affected

3. DATA POTENTIALLY EXPOSED
   - PII from education records (34 C.F.R. § 99.3): YES (limited)
   - Categories present in mailbox:
     - Student names and parent email addresses (one class, 22 students)
     - Parent-teacher email content from current school year
     - Grade-tracking spreadsheet for current quarter (one .xlsx
       attachment sent to Mr. Hwang from his department lead on
       April 18, 2026)
     - No SSN, driver's license, financial account, or biometric data
   - Approximate population: 22 students and their parent/guardian
     primary contacts

4. CONTAINMENT STATUS
   Contained.
   - Account disabled 15:07 CT
   - Password and recovery rotated; MFA enrollment audited and reset
   - Inbox forwarding rule removed and audit logged
   - Token and active session revocation completed
   - District-wide search for additional indicators of compromise
     completed; none found at time of classification

5. SEVERITY CLASSIFICATION
   Moderate.
   Rationale: Confirmed unauthorized access with PII from education
   records present in the mailbox. Contained within 41 minutes of attacker
   access. No SIS, financial, or identity-system access. Limited population.

6. NOTIFICATION OBLIGATIONS

   Internal:
   - Cabinet briefing: yes, today by 18:00 CT
   - District counsel: yes, today by 18:00 CT
   - Principal of Aurora Heights Elementary: yes, today by 17:00 CT
   - Teacher (Mr. Hwang): completed at 15:30 CT

   FERPA recordkeeping (34 C.F.R. § 99.32):
   - Record the unauthorized disclosure in the disclosure log
   - Recipient: unknown external actor; preserved IP and forwarding
     destination for potential law enforcement use

   State breach notification (Texas):
   - Tex. Bus. & Comm. Code § 521.053 — applies if "sensitive personal
     information" was acquired. The mailbox contained names and parent
     email addresses but no SSN, driver's license, financial account, or
     biometric data, so the strict statutory definition of "sensitive
     personal information" is not clearly met. However, parent-teacher
     content and grade data fall within the broader Pine Ridge ISD
     student data privacy posture under Tex. Educ. Code § 32.151 et seq.
   - Action: counsel review by tomorrow. If counsel determines § 521.053
     applies, notice without unreasonable delay and no later than
     60 days from discovery.

   Cyber insurance:
   - Carrier: [Carrier name from policy]
   - Policy notice deadline: 72 hours from discovery
   - Action: DPO submits notice today

   Federal:
   - FBI / IC3: optional at this severity; recommend reporting via IC3
     for indicator-sharing
   - CISA: voluntary; recommend reporting via CISA SAR
   - MS-ISAC: report via member portal for K-12 indicator sharing

   Federal program officer: not applicable. No grant-funded systems
   affected.

   State Education Agency (Texas):
   - Tex. Educ. Code § 11.175 — Texas Education Agency cybersecurity
     incident reporting. Notification within 48 hours for incidents
     meeting the statutory threshold. CTO confirms threshold met given
     unauthorized access to PII. Action: TEA notification submitted
     today by CTO.

   Other:
   - Affected families: under counsel guidance, courtesy notice to the
     22 affected families by end of week regardless of § 521.053
     determination, given parent-teacher content exposure
   - Aurora Heights staff: phishing awareness reminder via principal
     tomorrow

7. NEXT 24-72 HOURS
   24 hours (May 12-13):
   - Cabinet briefing — Maria Delgado, CTO
   - Counsel review of breach notification trigger — Aisha Carter, DPO
   - TEA notification submitted — Maria Delgado, CTO
   - Cyber insurance notice submitted — Aisha Carter, DPO
   - Forensic mailbox audit (which messages were opened) — SOC lead

   48 hours (May 14):
   - Counsel notification determination
   - Draft family notice if required — DPO and communications director
   - District-wide phishing simulation scheduling — CTO

   72 hours (May 15):
   - Family notice issued if required
   - Lessons-learned debrief scheduled — CTO

8. ROLE OF AI TOOLS IN THE INCIDENT
   No AI tool involvement at this time. The phishing email appears to
   have been crafted with generative AI (clean grammar, plausible tone)
   but no district AI tool is in scope.

Prepared by:  Aisha Carter, Data Privacy Officer
Distributed:  Maria Delgado (CTO), Dr. Carmen Velasquez (Superintendent),
              District Counsel (cc), Aurora Heights principal
Date:         May 12, 2026
```

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™.*
