---
name: emergency-operations-message
description: Drafts an EOC-style operational message during an active incident — for use inside the Emergency Operations Center, between the EOC and incident command, and between the district and first responders. Distinct from external-facing communications. Aligned with the National Incident Management System (NIMS) and Incident Command System (ICS) framework. Use when an incident commander, EOC chief, or operations chief needs to issue an internal situation update, resource request, or operational decision in NIMS/ICS-aligned format during an active incident.
---

# Emergency Operations Message

> Drafts an EOC-style operational message during an active incident — internal, NIMS/ICS-aligned, and built to be circulated inside the Emergency Operations Center, to incident command, and to first responders. Built for EOC chiefs, incident commanders, and operations chiefs.

## When to Use

- "Hail event hit two campuses. Draft the EOC operational message for the 1800 briefing."
- "Bus breakdown at the activity-route — draft the resource request to fleet and the operational message to dispatch."
- "Active boil-water notice from the city — draft the EOC operational message for campus principals."
- "Lockdown at our high school campus lifted at 1417 — draft the EOC operational message for the wrap."
- "Severe weather closed the district — draft the EOC operational message coordinating reentry."

This skill is for INTERNAL emergency operations traffic only. For external-facing parent and media messages, use the `crisis-comms-template` and `community-letter-drafter` skills in the communications and superintendent plugins.

## Inputs Needed

Required:

- Incident name (short, standard NIMS naming — e.g., "PRISD-2026-04-Hail")
- Operational period (start and end times)
- Message type (Situation Update / Resource Request / Operational Decision / Wrap-up / Transfer of Command)
- Originator (name, ICS position — Incident Commander, EOC Director, Operations Section Chief, etc.)
- Recipients (positions and locations, not names where possible)
- Current incident status (one to three sentences in plain language)
- Affected campuses or facilities
- Current resource posture (what is deployed and where)

Optional:

- Resource requests (what is needed, where, by when)
- Operational decisions made or pending
- Next briefing / next operational period
- Any student-specific information (must trigger FERPA-aware handling)
- Mutual aid status
- Coordination with city / county Emergency Management

## Process

1. **Confirm message type.** Situation Update / Resource Request / Operational Decision / Wrap-up / Transfer of Command. Each has a slightly different structure, but all use the same header.
2. **Date-time stamp it.** Use 24-hour local time. NIMS/ICS messages are time-stamped to the minute.
3. **State who is sending and who needs to act.** ICS positions, not personal names where possible. Personal names appear in the signature block.
4. **State the incident status in plain language.** Two to three sentences maximum. The EOC is reading this fast.
5. **State affected campuses and the operational posture.** Use the campus list as a structured block, not a paragraph.
6. **State resource posture and any requests.** Be explicit about what is deployed, what is en route, and what is being requested. Resource requests should follow the standard ICS resource-request format: what, how many, when needed, where to report.
7. **State the operational decision or recommendation if applicable.** One sentence.
8. **Identify the next operational period and the next briefing.**
9. **Flag any student-specific information.** If the message touches identifiable students (e.g., a student injury, a student requiring family reunification), apply FERPA care. Refer to the student by initials and birthdate in internal traffic; full names appear only when operationally required (e.g., reunification rosters).
10. **Sign with name, ICS position, contact, and time.**

## Output Format

A short, structured message (most are half a page; wrap-up and transfer-of-command messages may run a full page):

```
EMERGENCY OPERATIONS MESSAGE

Incident:               [Incident name]
Operational period:     [Start HHMM] to [End HHMM] local, [Date]
Message type:           [Situation Update / Resource Request / Operational
                        Decision / Wrap-up / Transfer of Command]
DTG (date-time group):  [YYMMDD-HHMM] local
From:                   [ICS position] — [Name]
To:                     [List of ICS positions / units]
Cc:                     [As needed — superintendent, board liaison,
                        county/city EM]

1. CURRENT STATUS
   [Two to three sentences. Plain language. What is happening right now.]

2. AFFECTED CAMPUSES / FACILITIES
   - [Campus / facility] — [posture: open / sheltering / closed / evacuated /
     reunification active]
   - [Campus / facility] — [posture]

3. CURRENT RESOURCE POSTURE
   - Deployed: [resources, locations]
   - En route: [resources, ETA, destination]
   - Standby: [resources, location]

4. RESOURCE REQUESTS (if any)
   | What                  | How many | When needed | Report to            |
   | --------------------- | -------- | ----------- | -------------------- |
   |                       |          |             |                      |

5. OPERATIONAL DECISION / RECOMMENDATION (if any)
   [One sentence stating the decision or the decision being recommended.]

6. STUDENT-SPECIFIC INFORMATION (if any)
   [Initials and DOB only in internal traffic, unless a full name is
   operationally required for reunification or medical transport. Apply
   FERPA care. Indicate where the full reunification roster is held.]

7. NEXT OPERATIONAL PERIOD AND NEXT BRIEFING
   Next operational period: [Start HHMM to End HHMM, Date]
   Next briefing:           [HHMM, Date, location or call-in]

8. SIGNATURE
   [Name, ICS position]
   [Contact — radio channel / phone]
   [Time of signing]
```

Tone: short, factual, no narrative flourish. The EOC reads this in 30 seconds. ICS positions over personal names. 24-hour time. Plain language. No external-facing softening.

## Compliance Notes

**AI use disclosure — federal context:** No federal AI-use disclosure is required on an internal EOC operational message. The EOC log should note when a message was drafted with AI assistance and approved by the originator.

**NIMS / ICS framework:** Federal alignment under the National Incident Management System and the Incident Command System. Districts using NIMS/ICS for school emergency operations should keep internal messages in ICS-recognizable structure (DTG, operational period, ICS positions, resource-request format) to enable joint operation with city and county Emergency Management.

**FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** Student-identifiable information appearing in internal emergency operations traffic remains an education record. Use initials and DOB in internal traffic; full names only where operationally required (reunification rosters, medical transport handoff). FERPA's health-or-safety emergency exception under 34 C.F.R. § 99.36 permits disclosure to appropriate parties (police, fire, EMS, public health) where the disclosure is necessary to protect the health or safety of the student or others.

**HIPAA boundary:** District schools are generally not HIPAA-covered entities for student health information held in education records — FERPA controls. However, when student health information is exchanged with EMS or a treating hospital, that information becomes subject to the receiving entity's HIPAA obligations once received.

**Coordination with city / county Emergency Management:** Internal district EOC messages should be shareable with the local emergency management agency under existing memoranda of understanding (MOU). Maintain copies of the operational message log.

**Retention:** Emergency operations records (logs, ICS forms, operational messages) should be retained per the district records retention schedule. Most state schedules require retention for at least three to seven years; insurance and litigation holds may extend retention.

## References

- See `references/eoc-message-types.md` if you author a quick reference for the five message types and their use cases.

## Examples

- See `examples/eoc-message-pine-ridge-hail-event.md` for a worked example: EOC operational message during a hail event that damaged the roofs of two district campuses.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your district? [Talk to us.](https://whitegloveai.com/contact)*
