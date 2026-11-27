---
name: cybersecurity-incident-classifier
description: Classifies a K-12 cybersecurity incident by severity (informational / low / moderate / high / critical) and lists the notification triggers — FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99), state breach notification laws, cyber insurance carrier, FBI / CISA / MS-ISAC, and the federal program officer if grant-funded systems are affected. Produces a structured classification memo. Use when an incident is detected (phishing compromise, ransomware, data exposure, lost device, vendor breach, account takeover) and the district needs to triage notification obligations.
---

# Cybersecurity Incident Classifier

> Classifies a cybersecurity incident and lists the notification obligations triggered. Built for chief technology officers, chief information security officers, and data privacy officers. The output drives the next 24-72 hours of district action.

## When to Use

- "A teacher's email account was compromised. Classify the incident."
- "Ransomware note on a campus file server. Classify and list notifications."
- "Vendor reported a breach affecting our data. Classify."
- "A staff laptop was stolen. Classify."
- "Phishing campaign hit 40 staff inboxes; some clicked. Classify."
- "MFA push fatigue attack succeeded against an admin account. Classify."

## Inputs Needed

Required:

- Incident type (phishing compromise, ransomware, data exposure, lost or stolen device, vendor breach, account takeover, denial of service, insider threat, other)
- Date and time first detected
- Discovery method (alert, user report, vendor notification, external party)
- Systems affected (email, SIS, LMS, identity, file storage, network, endpoint)
- Data potentially exposed (PII from education records, financial, HR, vendor, none confirmed)
- Approximate population affected (count of students, staff, families)
- Current containment status (contained / partial / not contained)
- Whether grant-funded systems are involved (E-Rate, ESSER, Title programs, IDEA, Perkins)

Optional:

- The state(s) of operation for the district (drives state law notification triggers)
- Cyber insurance carrier and policy contact
- Whether law enforcement has been contacted
- Vendor name if vendor breach
- Forensic firm engagement status

## Process

1. **Assign severity.** Five levels:
   - **Informational** — observed activity that did not result in unauthorized access (e.g., phishing attempts blocked).
   - **Low** — limited unauthorized access, no PII exposure confirmed, contained quickly (e.g., one staff account compromised, immediately disabled, no data accessed).
   - **Moderate** — unauthorized access with potential PII exposure, contained within hours (e.g., compromised account with email access, mailbox contains some PII).
   - **High** — confirmed PII exposure, multiple systems or accounts affected, operational disruption possible (e.g., ransomware on a file share with student records, vendor breach affecting district data).
   - **Critical** — districtwide operational impact, confirmed exfiltration of large PII set, SIS or identity system compromise, ransomware encrypting production systems.

2. **Map to notification obligations.** Each level triggers a different set:

   **All levels — internal:** incident commander notified, executive cabinet briefed for moderate and above, district counsel for moderate and above.

   **Moderate and above — cyber insurance:** carrier notified per policy. Many policies require notice within 24-72 hours of discovery to preserve coverage.

   **FERPA notification (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** FERPA itself does not impose a breach-notification mandate, but unauthorized disclosure of education records is a FERPA violation. The district must record the disclosure and the recipient if known (34 C.F.R. § 99.32). State breach laws drive the consumer-notice timing for the PII exposed.

   **State breach notification laws:** Every state has one. Common triggers — "personal information" (name plus SSN, driver's license, financial account, biometric) acquired by an unauthorized person. Common notification windows — "without unreasonable delay" with outer bounds from 30 to 60 days. Examples — Texas (Tex. Bus. & Comm. Code § 521.053), California (Cal. Civ. Code § 1798.82), New York SHIELD Act (N.Y. Gen. Bus. Law § 899-bb), Illinois Personal Information Protection Act (815 ILCS 530/), Massachusetts (M.G.L. c. 93H). PII-from-education-records elements are typically covered when they include personal identifiers.

   **FBI / CISA / MS-ISAC:** Critical incidents should be reported to CISA per the agency's voluntary reporting channel and, where ransomware is involved, to the FBI's Internet Crime Complaint Center (IC3) and the local FBI field office. The Multi-State Information Sharing and Analysis Center (MS-ISAC) provides K-12-specific coordination. Recommended for high and critical.

   **Federal program officer:** Where the affected systems are funded by a federal program (E-Rate per 47 C.F.R. Part 54 Subpart F; ESSER per 20 U.S.C. § 3401 et seq. and ARP Act; Title I per 20 U.S.C. § 6301 et seq.; IDEA per 20 U.S.C. § 1400 et seq.; Perkins per 20 U.S.C. § 2301 et seq.), notify the program officer per the program's reporting requirements. 2 C.F.R. § 200.113 imposes a broader fraud, bribery, or gratuity reporting duty for federal awards.

   **CIPA (47 U.S.C. § 254(h)(5)):** Not a breach trigger, but incidents involving compromised filtering or monitoring systems may require reporting in the next E-Rate cycle.

   **State Education Agency:** Most state education agencies have a cybersecurity incident reporting requirement. Texas — TEA cybersecurity incident reporting under Tex. Educ. Code § 11.175 within 48 hours of certain incidents. New York — NYSED reporting under Education Law § 2-d. State requirements vary; classify by district state.

3. **List actions and owners.** Per severity, list the next 24, 48, and 72 hours of work with named owners.

4. **Record the classification.** The memo is filed in the incident response folder; key facts roll into the annual cyber report.

## Output Format

A one-to-three page classification memo:

```
CYBERSECURITY INCIDENT CLASSIFICATION

Incident ID:            [Incident ID]
Date / time detected:   [Date and time]
Detection method:       [Alert / User report / Vendor notification / Other]
Classifier:             [CTO / CISO / DPO name]
Date of classification: [Date]

1. INCIDENT SUMMARY
   [Two to four sentences. Plain language. What happened, what is known
    now, what is still being investigated.]

2. SYSTEMS AFFECTED
   [List by system; identify whether grant-funded]

3. DATA POTENTIALLY EXPOSED
   - PII from education records (34 C.F.R. § 99.3): [yes / no / unknown]
   - Categories: [name, ID, grades, IEP, discipline, etc.]
   - Approximate population: [count]

4. CONTAINMENT STATUS
   [Contained / Partial / Not contained — with details]

5. SEVERITY CLASSIFICATION
   [Informational / Low / Moderate / High / Critical]
   Rationale: [one to two sentences]

6. NOTIFICATION OBLIGATIONS
   Internal:
   - [Cabinet briefing — yes/no, by when]
   - [District counsel — yes/no, by when]

   FERPA recordkeeping (34 C.F.R. § 99.32):
   - [Record the disclosure; recipient if known]

   State breach notification:
   - [State law citation and trigger evaluation]
   - [Notification timeline]

   Cyber insurance:
   - [Carrier name, policy contact, deadline]

   Federal:
   - [FBI / CISA / MS-ISAC — yes/no, by when]
   - [Federal program officer — by program, if grant-funded systems
      affected]

   State Education Agency:
   - [SEA reporting requirement — citation and deadline]

   Other:
   - [Vendor cooperation, law enforcement, families, staff]

7. NEXT 24-72 HOURS
   24 hours:
   - [Action — owner]
   - [Action — owner]
   48 hours:
   - [Action — owner]
   72 hours:
   - [Action — owner]

8. ROLE OF AI TOOLS IN THE INCIDENT (if applicable)
   - [Was an AI tool involved as cause, vector, or impact?]
   - [If so, AI Acceptable Use Policy review trigger]

Prepared by:  [Name, title]
Distributed:  [Cabinet, counsel, carrier, etc.]
Date:         [Date]
```

Tone: factual, neutral, time-sensitive. No speculation; mark unknowns as unknown.

## Compliance Notes

**AI use disclosure — federal context:** Where AI tools are factor in the incident (e.g., a vendor AI tool leaked data; a staff member entered PII into an unreviewed AI tool), the classification memo notes it. Triggers a review under the district AI Acceptable Use Policy.

**FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** No federal breach notification mandate in FERPA itself. 34 C.F.R. § 99.32 requires the district to record disclosures of education records. State breach laws drive consumer-notice timing.

**State breach notification:** State laws govern timing and content of notice to affected individuals and to state attorneys general. Examples — Texas (Tex. Bus. & Comm. Code § 521.053); California (Cal. Civ. Code § 1798.82); New York SHIELD Act (N.Y. Gen. Bus. Law § 899-bb); Illinois (815 ILCS 530/); Massachusetts (M.G.L. c. 93H). State law shifts; track at incident time.

**CIPA (47 U.S.C. § 254(h)(5)):** Not a breach trigger. Compromised filtering or monitoring may surface in the next E-Rate certification cycle.

**Federal grants (2 C.F.R. Part 200):** 2 C.F.R. § 200.113 disclosure duty for federal awards covers fraud, bribery, or gratuity. Program-specific officers should be notified for incidents affecting grant-funded systems even where § 200.113 is not technically triggered.

**State Education Agency:** Many states impose a cybersecurity incident reporting duty on districts. Texas — Tex. Educ. Code § 11.175. New York — Education Law § 2-d. Track district state.

**NIST AI Risk Management Framework (NIST AI 100-1):** Manage function — AI-involved incidents feed back to vendor review and policy update.

**Retention:** Classification memos retained per district records schedule, typically the longer of 7 years or as required by carrier and SEA.

## References

- See `references/coppa-ferpa-crosswalk.md` (in the `ai-acceptable-use-policy` skill) for the FERPA scope on what counts as PII from education records.

## Examples

- See `examples/teacher-email-compromise.md` for a worked example: classification of a single-account teacher email compromise.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your district? [Talk to us.](https://whitegloveai.com/contact)*
