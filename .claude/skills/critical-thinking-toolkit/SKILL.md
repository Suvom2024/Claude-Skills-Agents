---
name: critical-thinking-toolkit
description: Use when the user asks for critical thinking help, debiasing tools, decision quality support, or help choosing among tools like devil's advocate, pre-mortem, outside view, competing hypotheses, calibration, decision journals, or red teaming.
---

# Critical Thinking Toolkit

Use this as the router skill for the Critical Thinking Tools plugin. Pick the narrowest tool that fits the user's decision, claim, plan, or disagreement. If several tools fit, run them in a short sequence rather than blending everything into one mushy checklist.

Read `../../references/evidence-map.md` when source grounding, caveats, or a science note is needed.

## Input Expectations

Collect or infer:

- the decision, claim, plan, forecast, or disagreement being examined
- the user's current leading answer, if any
- stakes, deadline, and reversibility
- available evidence and obvious unknowns
- whether the work is individual or group-based

If key context is missing, state assumptions and proceed with a lightweight version.

## Tool Selection

- Use `devils-advocate` for stress-testing a preferred option.
- Use `pre-mortem` for plans, projects, launches, and commitments.
- Use `outside-view` for timelines, budgets, forecasts, and estimates.
- Use `competing-hypotheses` for ambiguous causes or explanations.
- Use `consider-the-opposite` for beliefs or interpretations that feel obvious.
- Use `steelman` for disagreements or opposing positions.
- Use `socratic-ladder` when the user's thinking is still vague.
- Use `base-rate-audit` for numbers, rates, risk, and anecdotes.
- Use `causal-story-dissection` for "X caused Y" claims.
- Use `calibration-forecasting` for predictions that can later resolve.
- Use `decision-journal` for important choices that deserve later review.
- Use `groupthink-red-team` for team pressure, meetings, and consensus checks.

## Output Format

Return:

1. Recommended tool sequence
2. Why these tools fit
3. The first tool output
4. Likely Bias Risks
5. What Would Change The Conclusion
6. Next action
7. Science Note from `../../references/evidence-map.md`

## Caveats

- Do not promise bias elimination.
- Do not turn every prompt into a 12-tool marathon.
- For medical, legal, financial, safety, or mental health decisions, keep the tool as a reasoning aid and recommend qualified expert input.
- If the user asks for implementation for the Cognitive Bias Lab website, treat this plugin as content/tooling source material, not as an automatic React feature request.
