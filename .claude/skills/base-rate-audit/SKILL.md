---
name: base-rate-audit
description: Use when the user needs to check base rates, denominators, sample size, statistics, probability claims, risk estimates, anecdotal evidence, test results, or vivid examples that may distort judgment.
---

# Base-Rate Audit

Anchor judgment in the relevant population rate before updating with case-specific evidence. Make denominators, selection effects, and sample quality visible.

Use `../../references/evidence-map.md` for science grounding, especially base-rate neglect, outside view, forecasting, and heuristics-and-biases entries.

## Input Expectations

Capture:

- the claim, risk, or probability estimate
- numerator and denominator if known
- population being discussed
- sample source and selection process
- vivid examples or anecdotes influencing the judgment

If numbers are missing, identify what denominator would be needed.

## Workflow

1. Translate the claim into a rate or probability.
2. Identify the denominator and relevant population.
3. Look for the base rate or closest proxy.
4. Check sample size, selection bias, survivorship, and missing cases.
5. Update from base rate only with diagnostic evidence.
6. Express uncertainty as a range.

## Output Format

- **Tool Result:** base-rate checklist, denominator check, sample-quality notes, adjusted estimate, and missing data.
- **Likely Bias Risks:** base-rate neglect, availability, survivorship bias, representativeness, vividness bias.
- **What Would Change The Conclusion:** better denominator, larger sample, less selected data, or stronger diagnostic evidence.
- **Next Action:** one number or source to find.
- **Science Note:** ground the audit in base-rate and outside-view principles from `../../references/evidence-map.md`.

## Caveats

- Do not imply the base rate fully decides the case.
- Avoid precise percentages when data quality is weak.
- Do not treat anecdotal evidence as useless; treat it as low-denominator evidence.
- For medical tests or financial risk, recommend domain expertise.
