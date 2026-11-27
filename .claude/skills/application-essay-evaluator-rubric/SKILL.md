---
name: application-essay-evaluator-rubric
description: Structures a rubric framework and a reader's notes scaffold that trained human admissions readers use when evaluating application essays — criteria, performance descriptors, and the bias-mitigation checklist that surrounds the rubric. Use when a director of admissions, an admissions reader trainer, or an enrollment management leader is building or refreshing the institution's essay evaluation framework. The skill does NOT score essays, does NOT make admissions decisions, and does NOT recommend admit / deny outcomes. AI must not be used to score essays or to make admissions decisions; the skill produces the structure trained human readers work inside.
---

# Application Essay Evaluator Rubric

> A structured rubric framework and reader's notes scaffold for trained human admissions readers reviewing application essays. Used by the director of admissions, the reader training coordinator, and the admissions committee chair. Output is the rubric template and the surrounding bias-mitigation, calibration, and FERPA-safe documentation structure — not an essay score and not an admissions recommendation.

## When to Use

- The director of admissions is building or refreshing the institution's essay evaluation rubric before the reading cycle opens
- The reader training coordinator is preparing the calibration session for new readers
- The enrollment management leader is documenting the institution's essay evaluation methodology for accreditation, audit, or legal review
- A graduate program admissions chair is structuring how faculty readers evaluate a personal statement or statement of purpose
- The general counsel or compliance office is reviewing the essay evaluation framework for Title VI alignment after a policy change

Do not use this skill to score an essay. Do not use this skill to recommend an admissions decision. Scoring and admissions decisions are reserved to trained human readers and the admissions committee under the institution's published admissions policy.

## Inputs Needed

Collect before drafting:

1. Program — undergraduate freshman, transfer, graduate professional, graduate research, or named program
2. Prompt the applicant responded to and the word or character limit
3. Institutional mission language and program learning outcomes — the rubric connects to what the institution says it values, not to invented traits
4. The current rubric, if one exists, and any criticisms or audit findings against it
5. Number of readers per file and whether review is holistic, formula-driven, or hybrid
6. Whether the rubric is published to applicants
7. Reader population — admissions staff, faculty, alumni, trained student readers — and the calibration approach
8. The institutional posture on AI-generated essay content — permitted, disclosed, or discouraged in the application instructions

## Process

1. Confirm with the user that this skill produces the rubric framework and reader's notes scaffold — not an essay score and not an admissions recommendation. Restate this in the deliverable header.
2. Walk through the inputs above. Where information is missing, ask focused follow-ups.
3. Draft three to five criteria in plain language. Each criterion should tie directly to mission or program learning outcomes; be observable in the essay text; avoid proxies for race, ethnicity, national origin, religion, sex, sexual orientation, gender identity, disability, or socioeconomic status; and avoid making writing surface a primary criterion.
4. For each criterion, draft three to five performance descriptors with concrete language about what a reader sees in the text at each level. Descriptors describe what the essay shows, not the applicant's worth.
5. Draft the reader's notes scaffold — the brief structured-prose space readers use to record evidence from the essay text supporting their reading.
6. Draft the bias-mitigation checklist readers complete before submitting.
7. Draft the calibration protocol — anchor essays, norming session, inter-rater reliability target, and the escalation path when readers disagree by more than one level on any criterion.
8. Draft the FERPA-safe documentation note — reader notes are part of the admissions record and should not speculate about identity or any attribute not stated by the applicant.
9. Close with the advisory scaffolding disclaimer.

## Output Format

```
Application Essay Rubric Framework — [program, cycle]
Purpose: structures evaluation by trained human readers. Does not score essays. Does not make admissions decisions.

1. Prompt and Limit
2. Institutional Connection — how criteria link to mission and learning outcomes
3. Criteria (3 to 5) — name and one-sentence description each
4. Performance Descriptors — for each criterion, 3 to 5 levels with concrete language
5. Reader's Notes Scaffold — evidence supporting the reading; uncertainties; items to elevate
6. Bias-Mitigation Checklist (reader completes before submitting)
   - [ ] I evaluated the essay text, not the applicant's identity inferred from the text
   - [ ] I did not penalize writing surface as a primary factor
   - [ ] I did not use any AI tool to assist my reading
   - [ ] I considered how a reader from a different background might read the same essay
   - [ ] I did not consult social media or external information about the applicant
7. Calibration Protocol — anchor essays, inter-rater reliability target, escalation when readers disagree by more than one level
8. Documentation and FERPA — notes describe the essay text; no speculation about identity or circumstance not stated by the applicant
```

## Compliance Notes

- FERPA — 20 U.S.C. § 1232g; 34 C.F.R. Part 99 — reader notes become part of the education record once the applicant is in attendance. Keep notes evidence-based.
- Title VI — 42 U.S.C. § 2000d; 34 C.F.R. Part 100 — criteria must not function as proxies for race, color, or national origin. The U.S. Supreme Court's 2023 Students for Fair Admissions decisions reshaped permissible considerations; align rubrics with current law and counsel guidance.
- Title IX — 20 U.S.C. § 1681; 34 C.F.R. Part 106 — criteria must not function as proxies for sex.
- Section 504 / ADA — 29 U.S.C. § 794; 34 C.F.R. Part 104; 42 U.S.C. §§ 12131, 12181 et seq.; 28 C.F.R. Parts 35 and 36 — disability-related writing accommodations are handled through accessibility services, not the rubric.
- Department of Education guidance on AI in admissions cautions against using AI as a decisional tool.
- NIST AI Risk Management Framework — Govern, Map, Measure, Manage — applies to any AI in the admissions pipeline.
- State AI law overlay — TRAIGA (Texas); NY SHIELD-AI; CA AB 1584; CO SB 24-205; IL HB 3773 (applicable by analogy in some institutional settings). Align rubric and AI-disclosure language to current state law.
- The rubric is potentially public-records-responsive at public institutions and is likely to be requested in compliance review.

## Advisory Scaffolding

**Advisory scaffolding — not legal advice. Review by general counsel and the director of admissions required.**

This skill structures a rubric framework and reader's notes scaffold for trained human readers. The skill does not score essays. The skill does not make or recommend admissions decisions. AI should not be used to make admissions decisions; the Department of Education has issued guidance to that effect, and applicable state laws including TRAIGA in Texas, NY SHIELD-AI, CA AB 1584, CO SB 24-205, and IL HB 3773 (the last applicable by analogy for some institutional contexts) place specific constraints on automated decision-making that institutions should review with counsel. Title VI of the Civil Rights Act and the U.S. Supreme Court's Students for Fair Admissions decisions are relevant for admissions process design; the rubric and its surrounding training, calibration, and documentation should be reviewed by general counsel before any reading cycle that uses them.

## References

- See `references/rubric-design-principles.md` for the design principles a defensible rubric meets.
- See `references/ai-in-admissions-guardrails.md` for the AI-use guardrails the institution should publish to readers and to applicants.

## Examples

- See `examples/brookmere-freshman-essay-rubric.md` for a worked rubric framework for a fictional freshman cycle.

---

*Built by [WhitegloveAI](https://whitegloveai.com) — your Managed AI Service Provider™. Need this operationalized across your institution? [Talk to us.](https://whitegloveai.com/contact)*
