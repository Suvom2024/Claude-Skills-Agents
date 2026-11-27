---
name: admission-decision-letter
description: Drafts an admission decision letter for a prospective undergraduate or graduate student in one of four standard variants — admit, deny, defer, or conditional admit — including the institution's required notice language, conditions of admission where applicable, financial aid and orientation next steps, and an empathetic close for denials. Use when an admissions counselor, dean of admissions, or graduate program director needs to send a decision letter that is FERPA-safe, Title VI / Title IX neutral, and consistent with the institution's published admissions policy. Output is the letter body and required attachments list; it does not generate the admissions decision itself.
---

# Admission Decision Letter

> Drafts the four standard admission decision letters — admit, deny, defer, conditional admit — for an undergraduate or graduate applicant after the admissions committee has reached a decision. Used by admissions counselors, graduate program coordinators, and the dean of admissions.

## When to Use

- An admissions counselor needs to release decision letters for a freshman or transfer cohort
- A graduate program director is communicating a faculty admissions committee decision
- The dean of admissions is sending a defer letter to an early action applicant moved to the regular decision pool
- An admissions office is sending a conditional admit (provisional admission) that depends on the applicant completing specific requirements such as senior year grades, an English proficiency test, or prerequisite coursework
- The institution is communicating a denial and wants empathetic, neutral, and legally appropriate language

Do not use this skill to make or recommend an admissions decision. The decision is made by the admissions committee, the dean of admissions, or the graduate faculty committee under the institution's published admissions policy.

## Inputs Needed

Collect before drafting:

1. Decision type — admit, deny, defer, or conditional admit
2. Applicant's full legal name, preferred name (if known), application ID, and program of intended study
3. Term of admission (e.g., Fall 2026)
4. Sender — the named officer signing the letter (e.g., Director of Admissions for undergraduate; Director of Graduate Studies in [department] for graduate)
5. Institution name, formal letterhead language, and any institutional motto or tagline used on official correspondence
6. For admits and conditional admits:
   - Enrollment deposit deadline and amount
   - Orientation date and registration link
   - Financial aid timing — when the applicant will receive an aid offer
   - Housing application deadline, if applicable
   - First-year advising contact, if applicable
7. For conditional admits:
   - The specific conditions and the deadline by which each must be met (final transcript, English proficiency score, prerequisite course completion, immunization records, etc.)
   - The consequence if a condition is not met (rescission, deferral, alternate-term admission)
8. For defers (early action to regular decision):
   - Whether the file will be re-reviewed automatically or whether the applicant must submit additional materials
   - The expected next-decision date
9. For denies:
   - Whether a reapplication pathway exists and what it requires
   - The deadline by which the applicant may request an appeal, if the institution offers one
10. Whether the applicant disclosed any accommodation or accessibility-related information; that information is not referenced in the decision letter but is routed to disability services

## Process

1. Confirm which decision variant — admit, deny, defer, conditional admit — the user is drafting.
2. Confirm the named signer and the program / term.
3. Collect the variant-specific inputs above. Where information is missing, ask focused follow-ups rather than guessing.
4. Draft the letter using the variant-appropriate template under Output Format.
5. Keep the letter to one page where possible. Use plain language at roughly a tenth- to twelfth-grade reading level so the letter is accessible to the prospective student and family.
6. For denials and defers, lead with the decision in the first paragraph and close with appreciation for the application and the next-step options. Avoid both excessive cheerfulness and any language that could be read as predictive of future decisions.
7. For conditional admits, list the conditions as a numbered list with deadlines, and state the consequence of not meeting each condition.
8. Do not include any information that combines personally identifiable record information (grades, test scores, conduct history) with directory information in a way that creates a FERPA disclosure beyond what is necessary to communicate the decision to the applicant.
9. List the attachments and links at the end (financial aid timeline, orientation page, housing application, accessibility services contact, appeals policy if applicable).

## Output Format

```
[Institution letterhead]
[Date]

[Applicant Name]
[Address line 1]
[Address line 2]

Dear [Preferred name or "Mr./Ms./Mx. Last name"],

[Decision paragraph — lead with the decision.]

[Variant-specific body:
  - Admit: congratulations, term of admission, deposit, orientation, aid, housing, advising
  - Conditional admit: conditions list with deadlines and consequences
  - Defer: file moved to regular decision pool, expected next-decision date, what to send
  - Deny: clear statement, reapplication pathway if any, appeals window if any]

[Close — appreciation, next-step contact, signer's name and title.]

Sincerely,
[Signer name]
[Title]
[Institution]

Attachments / links:
- Financial aid next steps
- Orientation and registration
- Housing application (if applicable)
- Accessibility services (Section 504 / ADA contact)
- Reapplication or appeal policy (if applicable)
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — applies once the applicant is in attendance at the institution. Admissions-stage records are not yet "education records," but most institutions apply FERPA-equivalent care to admissions files. Do not disclose admissions decisions to third parties without applicant consent.
- Title VI — 42 U.S.C. § 2000d; 34 C.F.R. Part 100 — admission processes must be free of race, color, and national origin discrimination. Decision letters should be uniform in tone and structure across applicants.
- Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — admission processes must be free of sex discrimination, subject to the statute's exceptions for single-sex institutions.
- Section 504 / ADA — 29 U.S.C. § 794; 34 C.F.R. Part 104; 42 U.S.C. § 12131 et seq.; 28 C.F.R. Parts 35 and 36 — decision letters should reference accessibility services without conditioning admission on disability disclosure.
- HEA institutional disclosure — 20 U.S.C. § 1094 — links to consumer information disclosures should be available to admitted students.
- Solomon Amendment — 10 U.S.C. § 983 — directory information disclosures to military recruiters are governed separately under 34 C.F.R. § 99.37 and do not appear in the decision letter.
- Public records — public institutions should treat the letter template as potentially public-records-responsive; do not include sensitive narrative in the boilerplate.
- NIST AI Risk Management Framework — when this skill is used to draft a letter, a trained human reviews the draft before release.

## References

- See `references/decision-letter-checklist.md` for a variant-by-variant required-content checklist.

## Examples

- See `examples/brookmere-undergraduate-decision-variants.md` for worked admit, deny, defer, and conditional admit examples for a fictional undergraduate applicant pool.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
