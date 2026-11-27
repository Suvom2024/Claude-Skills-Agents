---
name: outside-view
description: Use when the user needs an outside-view estimate, reference class check, planning fallacy correction, timeline review, budget sanity check, probability estimate, or base-rate-informed forecast.
---

# Outside View

Shift the user from "How will this specific case unfold?" to "What happened in similar cases?" Start with reference classes and base rates, then update for case-specific evidence.

Use `../../references/evidence-map.md` for science grounding, especially the planning fallacy and forecasting entries.

## Input Expectations

Capture:

- the estimate or forecast to check
- the user's current inside-view number
- candidate reference classes
- comparable past cases and outcomes
- reasons this case may be easier or harder than average

If no reference class is available, propose 2-4 plausible classes and label confidence.

## Workflow

1. Define the target outcome and unit of measurement.
2. Identify the best available reference class.
3. Estimate the base rate or distribution from similar cases.
4. Compare the user's estimate to the reference class.
5. Adjust only for concrete, evidence-backed differences.
6. Produce a range, not just a point estimate.

## Output Format

- **Tool Result:** reference class, base-rate estimate, adjusted estimate, confidence range, and checklist.
- **Likely Bias Risks:** planning fallacy, optimism bias, anchoring, availability, base-rate neglect.
- **What Would Change The Conclusion:** better comparison data, changed constraints, or new evidence about execution capacity.
- **Next Action:** one data point to collect or estimate to revise.
- **Science Note:** connect to planning fallacy and forecasting evidence from `../../references/evidence-map.md`.

## Caveats

- Bad reference classes create bad estimates.
- Do not average incomparable cases just to look quantitative.
- Treat the outside view as an anchor, not a verdict.
- For financial forecasts, avoid giving investment advice unless qualified context is supplied.
