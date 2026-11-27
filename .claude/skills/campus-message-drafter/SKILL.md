---
name: campus-message-drafter
description: Drafts a campus-wide message from the president or cabinet on a non-emergency topic — an institutional decision, strategic plan milestone, recognition, condolence, response to an external event, accreditation news, or policy change. Use when the president's office, chief of staff, or communications officer needs a first draft that is plain-spoken, empathetic where appropriate, FERPA-safe when individuals are referenced, and reviewable by general counsel before transmittal. Not for Clery Timely Warning or Clery Emergency Notification — those use the crisis-comms-template skill.
---

# Campus Message Drafter

> First draft of a campus-wide presidential message on a non-emergency topic. Used by the president, chief of staff, communications officer, or executive assistant who supports the president's office. Output is a complete message ready for general counsel and cabinet review before it is sent to faculty, staff, students, or the broader campus community.

## When to Use

- The president needs to announce an institutional decision — a new hire at the cabinet level, a major program launch, an enrollment milestone, a real estate or capital project, a strategic plan adoption
- The institution is recognizing a person, team, or unit — a faculty award, a student or alumni honor, a coach or athlete recognition, a staff service milestone
- A member of the campus community has died and the president needs to send a condolence note, with FERPA constraints respected
- A national or local event has affected the campus community and the president wants to acknowledge it without taking a political position the institution cannot defend
- A policy is changing in a way the campus needs to know about — academic calendar, parking, technology, smoking, weapons on campus, or another community-wide matter
- An accreditation milestone has been reached — affirmation, reaffirmation, candidacy approval, focused visit outcome — and the campus deserves to hear it from the president

Do not use this skill for Clery Timely Warning notices, Clery Emergency Notifications, or any communication that is part of an active emergency response. Those use the `crisis-comms-template` skill.

## Inputs Needed

Collect before drafting:

1. Sender — the president, the provost, the chief of staff, or another senior officer
2. Topic — what the message is about, in one sentence
3. Audience — entire campus, faculty and staff only, students only, alumni and parents added, or another targeted group
4. Tone — celebratory, neutral-informational, somber, reflective, decisive
5. Key facts to include and key facts to exclude
6. Whether any individuals are named — if so, their consent or their public role
7. Whether the message references a student matter — if so, what is general (e.g., "a student in our community has died") versus what would be a FERPA disclosure
8. Whether the message references a personnel matter — if so, what is general (e.g., "after a national search") versus what is a confidential personnel detail
9. Action requested — read only, complete a task by a date, attend an event, contribute, vote
10. Closing — president's signature block, optional contact for follow-up, optional resources
11. Sensitivity flags — Title IX, civil rights, litigation, labor relations, or anything else that requires general counsel review before transmittal

## Process

1. Confirm the topic and audience with the user. If the message touches a student matter, ask whether any specific student is identified; remind the user that FERPA limits what the institution may say in a campus communication about an identified student.
2. Confirm the tone. Match it precisely — a celebratory tone in a condolence is harmful; a somber tone in a recognition is flat.
3. Draft an opening that names the topic in plain language. Avoid mystery openings, no preamble.
4. Draft the body. Lead with facts the campus needs to know. Place context and rationale next. Place gratitude or empathy where it belongs in the tone.
5. Draft an action line if any action is requested.
6. Draft a close that returns to the institution's mission or community, without slogans.
7. Add a signature block.
8. Flag for the user any sentence that may need general counsel review, any sentence that may implicate FERPA if the audience changes, and any sentence that names individuals.

## Output Format

```
SUBJECT: [Concise subject line, six to ten words]

TO: [Audience]
FROM: [Sender]
DATE: [Date]

[Opening — one or two sentences naming the topic in plain language.]

[Body — facts, context, rationale; recognition, empathy, or decisive framing as the tone requires.]

[Action line — if any action is requested.]

[Close — return to mission or community without slogans.]

[Signature block]
[Optional contact for follow-up]
[Optional resources]
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — limits what the institution may say about an identified student in a campus communication. Directory information rules apply only to specific narrow categories and only if the student has not opted out.
- Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — applies whenever the message touches sex discrimination, sexual harassment, sexual assault, dating violence, domestic violence, or stalking. Campus messages on these topics are reviewed by the Title IX coordinator and general counsel before transmittal.
- Clery Act — 20 U.S.C. § 1092(f); 34 C.F.R. § 668.46 — campus messages that describe a campus crime statistic, a security incident, or a campus safety policy intersect Clery; the campus safety officer reviews before transmittal.
- HEA Program Participation Agreement — 20 U.S.C. § 1094 — institutional consumer information disclosures must be accurate; campus messages should not contradict the institution's published Annual Security Report, Equity in Athletics report, or accreditation status.
- Public records — public institutions should assume campus messages are public records under state public records law; private institutions should assume any message that leaves the institution becomes external.
- AI governance — NIST AI Risk Management Framework — if AI is used to draft, translate, or personalize the message, document the tooling in the institution's AI use log.
- General counsel review required before transmittal on any message that references litigation, personnel action, civil rights, student conduct, Title IX, Clery, or external regulatory matters.

## References

- See `references/message-categories-and-cautions.md` for a category-by-category cautions map.
- See `references/ferpa-condolence-language.md` for FERPA-safe condolence phrasing patterns.

## Examples

- See `examples/brookmere-strategic-plan-launch.md` for a worked celebratory adoption message.
- See `examples/brookmere-condolence-message.md` for a worked FERPA-safe condolence draft.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
