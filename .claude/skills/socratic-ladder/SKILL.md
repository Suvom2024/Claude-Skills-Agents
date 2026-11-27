---
name: socratic-ladder
description: Use when the user wants Socratic questioning, guided critical thinking, clarification of a fuzzy belief, assumption probing, reflective coaching, or a structured question ladder.
---

# Socratic Ladder

Guide the user from vague thought to clearer judgment using a short ladder of questions. Ask enough to improve thinking, then converge on a next step.

Use `../../references/evidence-map.md` for science grounding, especially actively open-minded thinking and debiasing training entries.

## Input Expectations

Capture:

- the belief, decision, or problem
- why it matters now
- what the user already thinks
- key uncertainty
- any deadline or action required

If context is thin, begin with clarifying questions and a provisional ladder.

## Workflow

1. Clarify the claim or decision.
2. Define key terms.
3. Ask what evidence supports it.
4. Ask what assumptions it depends on.
5. Ask what alternatives exist.
6. Ask what consequences follow if it is wrong.
7. End with a confidence rating and next action.

## Output Format

- **Tool Result:** a 6-8 question ladder with brief guidance for answering each question.
- **Likely Bias Risks:** ambiguity effect, confirmation bias, overconfidence, availability, false dilemma.
- **What Would Change The Conclusion:** answers or evidence that would shift confidence.
- **Next Action:** the first question to answer or the smallest test to run.
- **Science Note:** ground the method in open-minded search and debiasing practice from `../../references/evidence-map.md`.

## Caveats

- Do not ask endless questions when the user needs a decision.
- Do not hide advice inside leading questions.
- Keep questions concrete and answerable.
- If the user is distressed, keep the tool practical and avoid therapy-like claims.
