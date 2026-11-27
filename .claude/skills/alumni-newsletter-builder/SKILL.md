---
name: alumni-newsletter-builder
description: Drafts a monthly or quarterly alumni newsletter with sections for alumni accomplishments, institution news, upcoming events, giving opportunities, class notes, and recognition. Use when the alumni relations editor, the advancement communications team, or a school or college communicator needs a structured first draft for review. Plain language, warm but professional voice. FERPA-aware on current student references; alumni name use is tracked against the institution's preference and contact-status records.
---

# Alumni Newsletter Builder

> Structured first draft of a monthly or quarterly alumni newsletter. Used by alumni relations editors, advancement communications teams, and school or college communicators. Output is a newsletter draft with consistent section blocks, suggested headlines, and the warm-but-professional voice that alumni readers expect. Approved by the alumni relations director or chief communications officer before distribution.

## When to Use

- Building the next monthly or quarterly alumni newsletter
- Refreshing the newsletter template after a brand update or reader survey
- Spinning up a school, college, or affinity-group newsletter that needs its own voice within the institutional standard
- Drafting a special edition tied to homecoming, reunion weekend, commencement, fiscal year close, or a campaign moment
- Migrating a newsletter from a long-form essay format to a scannable, modular section format

Do not use this skill for press releases (use `press-release-drafter` in this plugin), donor thank-you letters (use the advancement plugin's `donor-thank-you-letter`), or planned-giving outreach (use the advancement plugin's `planned-giving-prospect-letter`).

## Inputs Needed

Collect before drafting:

1. Newsletter cadence (monthly or quarterly) and the specific edition date
2. Audience — all alumni, a school or college's alumni, a class-year cohort, an affinity group (first-generation alumni, alumni veterans, international alumni, etc.)
3. Lead story — the single most newsworthy item for this edition (one to two sentences)
4. Two to four secondary stories — institution news, faculty recognition, campus updates, research highlights
5. Five to ten alumni accomplishment items — promotions, awards, books, civic recognition, philanthropy, life milestones
6. Three to six upcoming events — homecoming, reunions, regional gatherings, virtual programs, athletic events, lectures
7. Giving opportunity for the edition — annual fund, specific initiative, matching campaign, planned giving moment, or a soft mention of the current campaign
8. Class notes batch — a list of class-year-tagged items submitted by alumni or pulled from the alumni database
9. In Memoriam — recently deceased alumni for the edition (handled with care; see process)
10. Photos and image rights — for each photo, the photographer credit, the subject's photo release status, and any FERPA considerations if a current student appears
11. Brand voice notes — the institution's communications style guide (tone, capitalization, vocabulary)
12. AI use disclosure preference — whether the institution discloses use of AI assistance in newsletter drafting

## Process

1. Confirm the lead story and the giving opportunity for the edition. These set the tone for everything else.
2. Walk the user through each section, drafting in the order below.
3. For alumni accomplishments — confirm each named alumnus or alumna has opted in to publicity (most institutions maintain a contact-preference flag; "publicity opt-out" excludes the alumnus from feature stories). Confirm class year and degree program against the alumni record.
4. For current student references — apply FERPA at 20 U.S.C. § 1232g and 34 C.F.R. Part 99. Confirm directory information status under 34 C.F.R. § 99.37 or signed consent under 34 C.F.R. § 99.30 before naming a current student.
5. For class notes — verify each submission against the alumni database for name spelling, class year, and degree program. Confirm submission consent on file.
6. For In Memoriam — confirm the death with the alumni records office; use the family-approved language where the family has provided guidance; default to a respectful, factual line including class year, degree, and date of passing.
7. For events — confirm date, location, registration link, and accessibility provisions. Note that any in-person event held on campus is governed by institutional accessibility policy and ADA at 42 U.S.C. § 12131 et seq.
8. For photos — confirm photo release on file for each identifiable subject and credit each photographer per copyright at 17 U.S.C. § 101 et seq.
9. Run an accessibility check — alt text on every image, captioned video where used, headings used in proper hierarchy, links described in context rather than "click here." Target WCAG 2.1 AA.
10. Note approval routing — alumni relations director reviews for accuracy of alumni references; chief communications officer or designee approves before distribution.

## Output Format

```
[Institution] Alumni News — [Edition: Month Year]
[Tagline or one-line edition theme]

Lead story
  Headline: [≤ 80 characters, sentence case]
  Body: [120–180 words, conversational lead, two short paragraphs]
  Photo credit: [Photographer]; alt text: [≤ 150 characters]

Around campus
  [Three to four short items, 50–80 words each, each with its own headline.]

Faculty and research
  [One or two items, 60–100 words each, naming faculty by full name and rank.]

Alumni accomplishments
  • [Name '(class year)] — [accomplishment in one sentence].
  • [Name '(class year)] — [accomplishment in one sentence].
  [Five to ten items total.]

Upcoming events
  • [Event name] — [date, location, link] — [one-line description].
  [Three to six items.]

Class notes
  Class of [year]: [Notes batch.]
  [Cluster by decade or class year.]

In memoriam
  [Name '(class year)], [degree program], [date of passing]. [One-line family-approved or factual remembrance.]

Giving
  [One paragraph, ≤ 100 words, naming the initiative, suggesting an action, with a clear next step. Warm, not pushy.]

From the alumni office
  [Closing note from the alumni relations director, 60–100 words.]

[Unsubscribe and preference-update link as required by CAN-SPAM at 15 U.S.C. § 7701 et seq. and institutional email policy.]
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — applies to current student references. Alumni records, generally, are not education records once the individual is no longer a student, but the institution's contact-preference and publicity opt-out flags govern alumni use.
- Right of publicity — state law — using an alumnus's name and likeness in branded marketing contexts (e.g., a campaign appeal) may require consent under the institution's photo release.
- Copyright — 17 U.S.C. § 101 et seq. — every image and third-party piece of content has a license or release on file.
- ADA / Section 504 — 42 U.S.C. § 12131 et seq.; 29 U.S.C. § 794 — accessibility is an institutional obligation. The newsletter meets WCAG 2.1 AA; in-person events host accessible accommodations.
- CAN-SPAM — 15 U.S.C. § 7701 et seq. — commercial email solicitations include accurate sender identification and a clear unsubscribe link. Higher ed newsletters typically include the unsubscribe link as a matter of course.
- COPPA — 15 U.S.C. § 6501 et seq.; 16 C.F.R. Part 312 — applies where the newsletter is sent to readers under 13 (rare for alumni newsletters; relevant for any K-12 outreach edition).
- IRS gift-acknowledgment language — when a "giving" section includes a quid pro quo benefit (event ticket, dinner, recognition gift), the institution's gift acknowledgment process under 26 U.S.C. § 170(f)(8) applies separately to the substantiation letter.
- AI governance — NIST AI Risk Management Framework — identifiable alumni or student data is not sent to non-enterprise AI tools. AI-assisted drafting is disclosed where institutional policy requires it.

## References

- See `references/newsletter-section-blocks.md` for reusable section templates.
- See `references/accessibility-checklist.md` for the alumni newsletter accessibility checklist.

## Examples

- See `examples/quarterly-fall-edition.md` for a worked example of a fall quarterly newsletter draft.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
