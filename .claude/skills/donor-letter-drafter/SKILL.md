---
name: donor-letter-drafter
description: Drafts a presidential letter to a donor — recognition of a recent gift, stewardship update on a named fund, response to a giving inquiry, condolence to a donor family, or invitation to a campaign conversation. Use when the president's office or the vice president for advancement needs a plain, sincere, gift-history-aware letter from the president. Cites IRS § 170(f)(8) when the letter doubles as a gift acknowledgment, but defers detailed substantiation language to the advancement plugin's gift-acknowledgment-tax-letter skill. General counsel review is encouraged for any letter that creates or references a contractual obligation.
---

# Donor Letter Drafter

> Plain, sincere presidential letter to a donor. Used by the president, the vice president for advancement, the chief of staff, and the office of stewardship. Output is a draft letter ready for the president's review, with bracketed personalization fields the advancement office completes from the donor's giving history and from the gift record of the relevant named fund.

## When to Use

- The president is writing a personal note of recognition for a recent gift, beyond the formal gift acknowledgment the advancement office issues
- The president is providing a stewardship update on a named fund — a chair, professorship, scholarship, endowment, building, program — to the donor or donor family
- The president is responding to a giving inquiry from a longtime donor about a new initiative
- The president is writing a condolence letter to the family of a deceased donor, or writing to a donor on the death of a member of the donor's family
- The president is inviting a prospective donor to a campaign conversation
- The president is recognizing a milestone — a fortieth, fiftieth, or longer anniversary of giving; a cumulative giving threshold
- The president is responding to a complaint, a question, or a request from a donor

Do not use this skill to draft the formal tax-deductibility acknowledgment letter required for gifts of $250 or more under IRS § 170(f)(8). That letter has specific substantiation language and lives in the advancement plugin's `gift-acknowledgment-tax-letter` skill.

## Inputs Needed

Collect before drafting:

1. Donor name(s), salutation preference, and any relationship history with the president (first letter; longtime correspondent; classmate; trustee)
2. Donor giving history at a high level — cumulative giving, key funds the donor supports, any named recognition the donor holds
3. The occasion of the letter — gift, stewardship update, condolence, invitation, response, recognition
4. Specific facts the letter is responding to — gift date and amount or fund affected; named fund's purpose; recent outcomes
5. Tone — warm, sincere, celebratory, somber as the occasion requires
6. Whether the letter creates or references a contractual obligation (a pledge, a naming right, a memorandum of agreement) — if so, general counsel and the advancement office review before transmittal
7. Whether the letter doubles as a gift acknowledgment for IRS purposes — if so, route to the `gift-acknowledgment-tax-letter` skill for the substantiation language
8. Closing — president's signature; any additional signatures (spouse of the president for some social occasions, chair of the board for some institutional milestones)
9. Enclosures — annual fund report, named-fund impact report, photo, news clipping
10. FERPA implications — if the letter references a named scholarship's student recipient, confirm the student has consented to be identified by name to the donor

## Process

1. Confirm the occasion and the donor's relationship to the institution with the user. The letter's tone tracks the relationship.
2. Confirm specific facts. The strongest stewardship letters describe the named fund's impact in plain, specific language — the number of students supported this year, the research the chair holder has produced, the program outcomes. Vague gratitude letters land softly; specific letters land.
3. Draft the letter using the Output Format below. The president's voice is direct and warm. The institution is the subject of the work; the donor is the recipient of the gratitude.
4. For named scholarship updates that reference a recipient student, confirm FERPA consent. Without consent, describe the recipient at the aggregate level — "the four students supported by the Reyes Family Scholarship this year" rather than naming any student.
5. For condolence letters, follow the patterns in the campus-message-drafter's FERPA-safe condolence reference where the deceased is a member of the campus community.
6. Note any sentence that creates or references a contractual obligation. Pledge language, naming rights, memorandum-of-agreement references all require general counsel and advancement review before transmittal.
7. Enclose what the letter promises. If the letter says "I am enclosing this year's report on the Reyes Family Scholarship," the report is in the envelope. Promises in stewardship letters are kept.

## Output Format

```
[Institutional letterhead]
[Date]

[Donor full name and address]

Dear [salutation preference],

[Opening — one or two sentences naming the occasion in plain language. For gift letters, name the gift and the fund. For stewardship updates, name the fund and the period covered. For condolence, lead with the sympathy.]

[Body — specific facts. For gifts and stewardship: the impact of the gift in plain language — students supported, research produced, programs launched. For condolence: a sincere remembrance with one or two specifics drawn from what the donor's life or relationship with the institution made possible. For invitation: the conversation proposed, why now, and the practical next step.]

[Acknowledgment of the donor's continued or past partnership — sincere, not flattering.]

[Close — one sentence returning to the institution's mission or the relationship.]

With gratitude,

[President's signature]
[President's name and title]

Enclosure(s): [List]
```

## Compliance Notes

- IRS § 170(f)(8) — 26 U.S.C. § 170(f)(8) — written substantiation is required for gifts of $250 or more. The formal acknowledgment from advancement provides that; the president's letter does not substitute for it.
- IRS § 501(c)(3) — 26 U.S.C. § 501(c)(3); 26 C.F.R. § 1.501(c)(3)-1 — institutional tax-exempt status; the president does not opine on deductibility for a specific donor.
- IRS Publication 1771 — substantiation and disclosure rules; UBIT — 26 U.S.C. §§ 511–514 — referenced where donor benefits implicate it.
- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — limits identification of named scholarship recipients without consent.
- State charitable solicitation registration in the donor's state is maintained by advancement.
- Donor recognition and naming policies adopted by the board govern; the letter follows them.
- AI governance — NIST AI Risk Management Framework — AI used in donor communications is logged.
- General counsel review required for any letter referencing a pledge, naming right, memorandum of agreement, or planned gift instrument.
- Advancement review required for stewardship updates referencing fund spending or donor intent compliance.

## References

- See `references/donor-letter-occasions.md` for occasion-by-occasion guidance and sentence patterns.
- See `references/named-fund-stewardship-elements.md` for the elements of a named-fund stewardship update.

## Examples

- See `examples/brookmere-named-scholarship-stewardship.md` for a worked annual stewardship letter on a named scholarship.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
