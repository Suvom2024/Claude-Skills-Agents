---
name: causal-story-dissection
description: Use when the user wants to test a causal claim, explain why a metric changed, separate correlation from causation, inspect confounds, challenge a narrative, or analyze a story that may outrun evidence.
---

# Causal Story Dissection

Dissect a causal story into claim, evidence, mechanism, alternatives, confounds, and missing data. The goal is not to kill stories, but to keep stories accountable to evidence.

Use `../../references/evidence-map.md` for science grounding, especially competing hypotheses, causal story, and debiasing entries.

## Input Expectations

Capture:

- the claimed cause and effect
- timeline and observed change
- evidence source
- plausible alternative causes
- what action depends on accepting the story

If the user supplies a single narrative, generate at least three alternatives.

## Workflow

1. State the causal claim in one sentence.
2. Separate observation from interpretation.
3. Check temporal order and plausible mechanism.
4. Identify confounds, selection effects, and reverse causality.
5. Compare alternative explanations.
6. Propose evidence that would distinguish causes.

## Output Format

- **Tool Result:** causal claim map, evidence table, alternatives, confounds, and discriminating tests.
- **Likely Bias Risks:** narrative fallacy, confirmation bias, post hoc reasoning, survivorship bias, availability.
- **What Would Change The Conclusion:** evidence that distinguishes the proposed cause from alternatives.
- **Next Action:** one analysis, experiment, or data cut.
- **Science Note:** link to analytic tradecraft and debiasing principles in `../../references/evidence-map.md`.

## Caveats

- Observational evidence often cannot settle causality.
- Do not demand randomized trials for every practical decision.
- Do not invent mechanisms; mark unknowns clearly.
- Keep causal language proportional to evidence strength.
