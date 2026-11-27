---
name: work-order-summarizer
description: Drafts a closeout summary for a maintenance work order, covering status, what was done, root cause analysis, parts and labor, and follow-up actions. Use when a facilities or maintenance supervisor needs to write up a completed work order for the campus principal, the operations chief, the insurance carrier, or the maintenance management system record. Captures the operational story behind the ticket and identifies preventive-maintenance follow-up.
---

# Work Order Summarizer

> Drafts a one-page closeout summary for a completed maintenance work order. Built for facilities supervisors, maintenance leads, and operations chiefs who need a clean record of what happened, why, and what to do next.

## When to Use

- "Middle school HVAC failure — write the work order closeout."
- "Roof leak repair at the elementary campus — summarize the work order."
- "Boiler reset at the high school — draft the closeout summary."
- "Cafeteria walk-in cooler compressor replacement — work order summary for the principal."
- "Insurance is asking for the closeout on WO 2026-0312. Draft the summary."

## Inputs Needed

Required:

- Work order number and date opened
- Date closed
- Campus / facility and specific location (building, room number, system)
- System affected (HVAC, plumbing, electrical, roofing, structural, life safety, kitchen equipment, technology infrastructure, grounds, other)
- Requesting party (principal, teacher, custodian, automated alarm)
- Priority assigned at intake (emergency, urgent, routine, project)
- Symptoms reported
- Diagnostic findings
- Repair action taken
- Parts used (description and quantity)
- Labor hours (in-house and contracted)

Optional:

- Photographs (cross-reference only — do not embed)
- Root cause classification (failure mode — wear, design, installation, environmental, operator error, undetermined)
- Whether the failure has occurred before on the same asset
- Preventive-maintenance follow-up recommendation
- Warranty status of the affected component
- Cost breakdown (parts, labor, contracted)
- Disposition of replaced parts (returned to vendor, salvaged, scrapped)

## Process

1. **Capture the header.** Work order number, dates open and closed, campus, location, system, priority.
2. **State the reported symptom in plain language.** What did the requester see, hear, or feel.
3. **State the diagnostic finding.** What the technician actually found. Be specific.
4. **State the repair action.** Past tense. What was done, by whom, when.
5. **List parts and labor.** Description, quantity, hours. Contracted vs. in-house broken out.
6. **Identify the root cause.** Wear / design / installation / environmental / operator error / undetermined. If undetermined, say so plainly.
7. **Identify any preventive-maintenance follow-up.** PM schedule change, additional inspection, asset replacement, training, vendor callback. If no follow-up is needed, say so plainly.
8. **Note any pattern.** If this asset or this failure mode has been logged before, reference the prior work orders. If not, say so.
9. **Sign and date.** Identify the technician of record and the supervisor.

## Output Format

A one-page closeout summary:

```
WORK ORDER CLOSEOUT SUMMARY

Work order number:      [WO #]
Date opened:            [Date / time]
Date closed:            [Date / time]
Campus / facility:      [Campus]
Location:               [Building / room / system]
System:                 [HVAC / Plumbing / Electrical / Roofing / Life safety /
                        Kitchen equipment / Other]
Priority at intake:     [Emergency / Urgent / Routine / Project]
Requested by:           [Name and role, or "Automated alarm"]
Technician of record:   [Name]
Supervisor:             [Name]

1. REPORTED SYMPTOM
   [Two to three sentences in plain language. What the requester reported.]

2. DIAGNOSTIC FINDING
   [Two to four sentences. What the technician found on arrival. Be specific
   about the component, the failure mode, and the test results that supported
   the diagnosis.]

3. REPAIR ACTION
   [Two to four sentences. What was done, by whom, when. Past tense.]

4. PARTS AND LABOR
   Parts:
   - [Description] — [Quantity] — [Part number if available]
   - [Description] — [Quantity] — [Part number if available]
   Labor:
   - In-house: [Hours] @ [Names]
   - Contracted: [Hours] @ [Vendor name]

5. ROOT CAUSE
   [One sentence. Wear / design / installation / environmental / operator
   error / undetermined. If undetermined, say so plainly.]

6. PATTERN
   [One sentence. Whether this asset or failure mode has prior work orders.
   Reference WO numbers if so. Say "No prior work orders on this asset for
   this failure mode" if not.]

7. PREVENTIVE-MAINTENANCE FOLLOW-UP
   [One to three sentences. PM schedule change, additional inspection, asset
   replacement, training, vendor callback. Say "No follow-up required" if
   none.]

8. STATUS
   [Closed / Closed pending parts return / Closed pending follow-up WO #]

Technician: [Name, signature, date]
Supervisor: [Name, signature, date]
```

Tone: factual, plain-language, written so a principal who is not a mechanical engineer can read it. No jargon for jargon's sake. Where technical detail is necessary, include it — but explain it.

## Compliance Notes

**AI use disclosure — federal context:** No federal AI-use disclosure is required on an internal maintenance work order. Recommended practice: maintain in the maintenance management system a notation that the closeout summary was AI-assisted and reviewed by the technician of record and the supervisor before closing the ticket.

**FERPA (20 U.S.C. § 1232g and 34 C.F.R. Part 99):** Generally not implicated. Work order closeouts are facility records. Avoid referencing specific students by name even when the work order originated from a classroom incident.

**Insurance and warranty:** Where the work order is associated with an insurance claim or a warranty claim, the closeout summary may be required as supporting documentation. Maintain the original closeout text without modification when used for these purposes.

**Facility records retention:** Maintenance work orders are typically retained for three to seven years per state records retention schedule. Records associated with capital assets, building permits, or safety incidents may have longer retention. Records subject to litigation hold must be retained until released.

**Environmental and safety:** Work orders involving hazardous materials, asbestos abatement, lead paint, or refrigerant handling may have separate federal recordkeeping requirements under AHERA (15 U.S.C. § 2641 et seq. and 40 C.F.R. Part 763), EPA Section 608 (refrigerant management), and applicable OSHA standards. Reference those requirements in the closeout if applicable.

## References

- See `references/work-order-root-cause-categories.md` if you author a list of standard root-cause categories with examples.

## Examples

- See `examples/wo-hvac-failure-westbridge.md` for a worked example: HVAC failure work order closeout summary at a middle school campus.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your district? [Talk to us.](https://whitegloveai.com/contact)*
