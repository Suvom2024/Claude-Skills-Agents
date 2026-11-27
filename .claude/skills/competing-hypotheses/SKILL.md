---
name: competing-hypotheses
description: Use when the user needs Analysis of Competing Hypotheses, root-cause analysis, explanation comparison, investigation support, evidence matrix building, or help choosing among multiple plausible explanations.
---

# Competing Hypotheses

Compare explanations by testing how well each survives the evidence. Emphasize evidence that is inconsistent with hypotheses, not just evidence that seems supportive.

Use `../../references/evidence-map.md` for science grounding, especially Heuer's Analysis of Competing Hypotheses entry.

## Input Expectations

Capture:

- the observation or question to explain
- at least two plausible hypotheses
- available evidence and source quality
- missing evidence
- decision or action that depends on the explanation

If the user gives only one explanation, generate credible alternatives before evaluating.

## Workflow

1. State the analytic question.
2. Generate 3-5 plausible hypotheses.
3. List evidence, assumptions, and missing observations separately.
4. Build a consistency matrix: supports, inconsistent, neutral, or unknown.
5. Prioritize evidence that rules hypotheses out.
6. Identify the current leading hypothesis and the next evidence to collect.

## Output Format

- **Tool Result:** hypothesis list, evidence matrix, current ranking, and collection plan.
- **Likely Bias Risks:** confirmation bias, premature closure, availability, anchoring, narrative fallacy.
- **What Would Change The Conclusion:** evidence that would weaken the leading hypothesis or rescue a weaker one.
- **Next Action:** one discriminating question or evidence request.
- **Science Note:** ground the method in Analysis of Competing Hypotheses from `../../references/evidence-map.md`.

## Caveats

- Do not mistake the matrix for certainty.
- Do not overweight low-quality evidence because it is easy to list.
- Include "none of the above" when all hypotheses are weak.
- Keep sensitive investigations factual and non-accusatory.
