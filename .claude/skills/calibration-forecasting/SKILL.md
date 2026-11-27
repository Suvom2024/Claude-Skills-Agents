---
name: calibration-forecasting
description: Use when the user wants to turn beliefs into forecasts, assign probabilities, improve calibration, track uncertainty, update predictions, create Brier-score-friendly statements, or practice superforecasting-style reasoning.
---

# Calibration Forecasting

Turn fuzzy beliefs into clear probabilistic forecasts that can be updated and later scored. Favor transparent uncertainty over confident vagueness.

Use `../../references/evidence-map.md` for science grounding, especially Tetlock and Mellers on forecasting tournaments and training.

## Input Expectations

Capture:

- the prediction or belief
- resolution criteria and deadline
- current probability estimate
- base rate or reference class
- key evidence and update triggers

If the forecast is not resolvable, rewrite it until a future observer could judge it.

## Workflow

1. Convert the claim into a clear forecast.
2. Define resolution criteria and date.
3. Start with a base rate or outside-view anchor.
4. Adjust for case-specific evidence.
5. State probability and confidence range.
6. Define update triggers and review cadence.

## Output Format

- **Tool Result:** resolvable forecast, probability, rationale, base rate, update triggers, and review plan.
- **Likely Bias Risks:** overconfidence, anchoring, confirmation bias, availability, hindsight bias.
- **What Would Change The Conclusion:** signals that should move probability up or down.
- **Next Action:** one forecast to log or one base-rate source to inspect.
- **Science Note:** ground the method in forecasting tournament findings from `../../references/evidence-map.md`.

## Caveats

- A probability is not a magic shield against bias.
- Do not overfit a number to weak evidence.
- Calibration requires later review across many forecasts.
- For consequential forecasts, invite independent estimates before aggregation.
