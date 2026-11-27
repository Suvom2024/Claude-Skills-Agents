---
name: crisis-comms-template
description: Drafts the communications team's tactical crisis-comms playbook — media holding statement variants, talking points, journalist outreach script, social media response tree, FAQ document, internal comms cascade, and press-officer go-bag. Use when the chief communications officer, press secretary, or social media manager is building or refreshing the comms-team tactical playbook that wraps around the institution's Clery-triggered messages. Distinct from the president-cabinet plugin's `crisis-comms-template`, which covers presidential-voice messages and the Clery Timely Warning and Emergency Notification legal triggers.
---

# Crisis Communications Template (Tactical Playbook)

> Pre-drafted tactical artifacts the communications team uses during a crisis — media holding statements, talking points, journalist outreach scripts, social media response trees, FAQ documents, internal comms cascades, and a press-officer go-bag. Used by the chief communications officer, press secretary, social media manager, internal communications lead, and athletic communications director. Output is a playbook stored in the comms team's shared drive and adapted during an event. The on-duty press officer remains the spokesperson of record; this skill builds the materials the spokesperson uses.

## Differentiation from the president-cabinet skill

There are two `crisis-comms-template` skills in this library; they are complementary.

- **`president-cabinet/crisis-comms-template`** — Presidential-voice messages and Clery legal triggers: Timely Warning under 34 C.F.R. § 668.46(e), Emergency Notification under 34 C.F.R. § 668.46(g), post-event message, family liaison message, Title IX-coordinator note. Authors of record: campus safety chief and the institution's designated official.
- **`communications-marketing/crisis-comms-template`** (this skill) — Comms team's tactical playbook wrapping around those triggers: media holding statements, journalist outreach, social response, FAQ, internal cascade. Author of record: chief communications officer.

Use both.

## When to Use

- The communications team is writing or refreshing its tactical crisis playbook
- A new chief communications officer or press secretary has inherited an out-of-date playbook
- A tabletop exercise or after-action review has surfaced tactical gaps in media handling, social response, or internal cascade
- A recurring scenario — protest, weather, residence-hall threat, athletics incident, federal investigation, data breach — needs its own tactical sub-playbook
- The Annual Security Report cycle is approaching and the press office is aligning tactical materials with the president-cabinet plugin's Clery message templates

Do not use this skill during an active crisis. The on-duty press officer draws from the playbook; this skill builds the playbook.

## Inputs Needed

Collect before drafting:

1. Institution name (used only in examples; the playbook is jurisdiction-agnostic)
2. Names and 24/7 contact for the comms team — chief communications officer, press secretary, social media manager, internal comms lead, athletic communications director, after-hours backup
3. Authoritative spokespersons by scenario — campus safety chief, Title IX coordinator, general counsel, athletic director, president
4. Channels the institution operates — crisis page, mass email, social accounts, internal employee channel, athletics channels
5. Press list — local print and broadcast, regional outlets, sector outlets (Inside Higher Ed, Chronicle), national wire desks
6. Clery geography under 34 C.F.R. § 668.46 — campus, public property, non-campus buildings or property
7. Scenario categories the playbook needs to cover — weather, active threat, residence-hall incident, protest, federal investigation, donor controversy, accreditation status, athletics violation, data breach, faculty conduct, student death
8. Languages and accessibility — primary instructional language plus languages routinely used in family communications; WCAG 2.1 AA on every digital artifact

## Process

1. Confirm with the user the boundary between this tactical playbook and the president-cabinet Clery message templates. Restate the boundary in the playbook.
2. Draft the six tactical artifacts described in the Output Format. Each is structured for fast deployment with bracketed fill-in fields.
3. For each artifact, identify the activation trigger, the author of record, the approver, the audience, and the timing standard.
4. Apply FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — to references to identified students; role-based and aggregated references are the default.
5. Apply Clery — 20 U.S.C. § 1092(f); 34 C.F.R. § 668.46 — by reference; tactical artifacts do not substitute for the Timely Warning or Emergency Notification.
6. Apply Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — to communications on sex-based offenses.
7. Apply state open-records law overlay — for public institutions, drafts and internal cascade emails may be subject to disclosure.
8. Flag general counsel review checkpoints — federal investigation, litigation, settlement statements, accreditation status changes, donor controversy.
9. Note that the chief communications officer is the approving authority for the playbook before adoption.

## Output Format

Six core tactical artifacts.

**Artifact 1 — Media holding statement variants.** Two-to-three-sentence statements the press office releases while facts are still being established. One variant per scenario category. Each names the spokesperson, the authoritative source, and the next-update time. No speculation, no naming of parties, no causation claims.

**Artifact 2 — Talking points (Q&A).** Two-column format: anticipated question | approved answer. Eight to twelve question categories per scenario. "We don't know yet" is permissible; "no comment" is reserved for legal-sensitivity matters where general counsel has cleared it.

**Artifact 3 — Journalist outreach script.** Phone-first script for proactive outreach when the institution wants to shape the narrative ahead of inquiries. Identifies the journalist, the spokesperson, on-record and on-background material, and the call-back commitment.

**Artifact 4 — Social media response tree.** Decision tree for inbound — who responds, when to reply publicly versus DM, when to escalate, when to lock comments. Pre-drafted variants for concern, criticism, misinformation, off-topic, threat.

**Artifact 5 — FAQ document for the institutional website.** Public-facing FAQ on the crisis page, 10–20 questions, updated on a posted cadence. Plain-language, ADA-accessible, mobile-readable.

**Artifact 6 — Internal comms cascade.** Sequence and channel: cabinet → deans and vice presidents → all employees → all students → community partners. Pre-drafted email templates per tier.

**Press-officer go-bag (appendix).** One-page reference card: spokesperson contacts, after-hours numbers, statement-approval routing, social platform login owners, the crisis page link, and the link to the president-cabinet plugin's Clery templates.

## Compliance Notes

- Clery Act — 20 U.S.C. § 1092(f); 34 C.F.R. § 668.46 — the Clery Timely Warning under § 668.46(e) and Clery Emergency Notification under § 668.46(g) are produced from the president-cabinet plugin's `crisis-comms-template`, not this skill. This playbook coordinates around those statutory messages.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — identifying student information is not released in holding statements or FAQs without directory information status under 34 C.F.R. § 99.37 or written consent under 34 C.F.R. § 99.30. Aggregated, role-based references are the default.
- HIPAA — 45 C.F.R. Parts 160 and 164 — applies if the institution operates a student health center, academic medical center, or clinical site involved in the event.
- Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — informs communications on sex-based offenses, including VAWA-amended Clery categories.
- Section 504 / ADA — 29 U.S.C. § 794; 42 U.S.C. § 12131 et seq. — every digital artifact meets WCAG 2.1 AA; the crisis page renders accessibly on mobile.
- State open-records laws — for public institutions, holding statements, talking points, and internal cascade emails are likely subject to disclosure.
- General counsel review is required for the playbook before adoption and for any holding statement that references federal investigation, litigation, settlement, accreditation status, or donor controversy.
- AI governance — NIST AI Risk Management Framework — any AI used in social monitoring, sentiment analysis, translation, or transcription is documented. Identifiable individual data is not sent to non-enterprise AI tools.

## References

- See `references/holding-statement-variants.md` for the catalog of holding statements by scenario.
- See `references/social-response-decision-tree.md` for the inbound social media decision tree.

## Examples

- See `examples/residence-hall-incident-playbook.md` for a worked playbook for a residence-hall incident scenario.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
