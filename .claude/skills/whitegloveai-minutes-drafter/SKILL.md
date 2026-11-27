---
name: minutes-drafter
description: Drafts board of regents, trustees, or governors meeting minutes that satisfy the institution's bylaws and the applicable state open meetings law for public institutions. Captures attendance, quorum determination, motions and seconds, votes recorded by name on action items, discussion summary (not transcript), executive session entry and exit timestamps with statutory basis cited, and the approval and correction pathway. Use when the board secretary, clerk, or recording officer is converting meeting notes or a recording into draft minutes. Does not certify minutes — final approval and certification belong to the board itself.
---

# Minutes Drafter

> Structured first draft of board of regents / trustees / governors meeting minutes. Used by the board secretary, board clerk, or recording officer. Output is the draft document presented to the board for approval at the next meeting; minutes are not final until the board approves them by motion at a subsequent meeting.

## When to Use

- The board secretary is converting handwritten notes or a recording into draft minutes for the next meeting's approval calendar
- A committee clerk is preparing committee minutes for inclusion in the consent agenda
- A new board secretary needs a template that conforms to the institution's bylaws and the applicable state open meetings law
- Minutes must be corrected after the board has identified an error; the corrected version follows the same structure with the correction noted
- Minutes from a special, emergency, or retreat meeting must be drafted alongside the regular minutes

Do not use this skill to draft a verbatim transcript. Minutes are a summary of action taken; they are not a transcript. Where state law or bylaws require a recording, the recording is the transcript and the minutes are the summary.

## Inputs Needed

Collect before drafting:

1. Institution type — public or private; if public, the state of the institution
2. Body — full board, executive committee, standing committee (name)
3. Meeting type — regular, special, emergency, retreat, joint
4. Date, start time, location, public access details
5. The approved agenda for the meeting (the minutes should track the agenda order)
6. Attendance — members present, members absent (with excused/unexcused), members participating remotely (and whether bylaws or state law authorize remote participation toward quorum), staff and others in attendance who spoke or presented
7. Quorum determination — number required by bylaws, number present, time at which quorum was established
8. For each action item: text of the motion, name of the mover, name of the seconder, summary of debate (no transcript), roll call vote with each member's vote recorded by name, time of vote
9. For each discussion item: topic, presenters, summary of key points raised (not a transcript), any consensus or direction expressed
10. Executive session — time entered, statutory or bylaw basis for closure, topics considered (described at the level state law permits), time exited, any reportable action taken in open session after re-convening
11. Public comment — speakers (names if signed in), topic of each comment, time block
12. Recordings — whether the meeting was recorded and where the recording is held
13. AI tools — whether any AI transcription or note-taking tool was used; the vendor; whether subjects were notified

## Process

1. Confirm the meeting type, body, and applicable governance framework (state open meetings law for public institutions; bylaws for private).
2. Open the minutes with the masthead and attendance block.
3. Record quorum determination with the time it was established.
4. Track the agenda order. For each item, record the action taken in summary form. For consent agenda items, record the motion to approve, the seconder, the vote, and list the consent items by title.
5. For each separate action item, record the motion verbatim, the mover, the seconder, a brief summary of debate (one to three sentences), and the roll call vote by name. Public institutions generally require named votes on action items; private institutions may permit voice votes by bylaw.
6. For discussion items, record the topic, presenters, and a summary of key points without attributing positions to specific members beyond what the member would have a fiduciary or compliance reason to record.
7. Record entry into executive session with the time, the statutory or bylaw basis (citing the applicable section), and the topics in the manner state law permits. Record the time of return to open session. Record any reportable action taken in open session after re-convening.
8. Record public comment by speaker name (if signed in) and topic. Do not quote.
9. Record the time of adjournment.
10. Note any AI tooling used and the NIST AI RMF posture.
11. Insert the approval block — minutes are draft until approved by the board at the next meeting.

## Output Format

```
[Institution Name]
[Body] — [Regular / Special / Emergency / Retreat] Meeting Minutes — DRAFT

Date: [date]
Time: [start–end]
Location: [physical; virtual]

I. Attendance
   Present: [list]
   Absent: [list, excused / unexcused]
   Remote participation: [list, with bylaw or statutory authority]
   Staff and others: [list]

II. Quorum
   Quorum required: [number per bylaws]
   Quorum present: [number]
   Quorum established at: [time]

III. Call to Order
   Chair [name] called the meeting to order at [time].

IV. Approval of Prior Minutes
   Motion: [text]
   Mover: [name]
   Seconder: [name]
   Vote: [roll call by name; tally]

V. Consent Agenda
   Items: [list by title]
   Motion: [text]
   Mover: [name] Seconder: [name]
   Vote: [tally and named votes]

VI. Action Items
   [For each:]
   Item: [title]
   Motion: [verbatim text]
   Mover: [name] Seconder: [name]
   Debate summary: [1–3 sentences]
   Vote: [roll call by name; tally; time]

VII. Discussion Items
   [For each:]
   Item: [title]
   Presenter: [name]
   Summary: [key points; no transcript]

VIII. Committee Reports
   [Committee name — reporter — summary]

IX. Officer Reports
   [Officer — summary]

X. Executive Session
   Entered: [time]
   Statutory / bylaw basis: [cite section]
   Topics considered: [described at the level state law permits]
   Returned to open session: [time]
   Reportable action: [if any, recorded here; final action taken in open session]

XI. Public Comment
   Speakers: [list and topic]

XII. Adjournment
   Chair [name] declared the meeting adjourned at [time].

AI Tooling Note: [tool, purpose, vendor, NIST AI RMF posture; or "None used"]

Approval Block:
   These minutes are presented as DRAFT and become final upon approval by motion at a subsequent meeting.
   Approved: [date]
   Corrections (if any): [noted with date]

Respectfully submitted,
[Board Secretary]
```

## Compliance Notes

- For public institutions, the applicable state open meetings law sets requirements for minutes content, named-vote recording on action items, executive session minute requirements, and retention. Sunshine laws, open public meetings acts, and freedom of information acts vary in detail.
- For private institutions, the bylaws and state nonprofit corporate statute govern minute content. Fiduciary duties expect that minutes evidence due care.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — restricts the inclusion of personally identifiable student information in publicly posted minutes; student matters discussed in executive session are described in the open-session minutes only to the extent state law permits.
- The Higher Education Act assigns the board responsibility for Title IV institutional eligibility oversight — 20 U.S.C. § 1099c. Minutes should reflect board action on audit, financial responsibility, and accreditation matters.
- NIST AI Risk Management Framework applies to any AI transcription or note-taking; vendors and data flows should be documented.
- Retention — minutes are typically permanent institutional records and may be subject to public records requests for public institutions.

## Reviewers Required

General counsel and the board secretary or clerk must review the draft minutes before they are circulated to the board. The board itself approves and certifies minutes by motion at a subsequent meeting; until that motion passes, the minutes are draft.

## References

- See `references/named-vote-formatting.md` for guidance on recording roll call votes.
- See `references/executive-session-minutes.md` for a framework on what executive session content appears in open-session minutes.

## Examples

- See `examples/brookmere-regular-meeting-minutes.md` for a worked example of regular board meeting minutes.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
