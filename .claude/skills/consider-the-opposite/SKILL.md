---
name: consider-the-opposite
description: Use when the user wants to test a belief, interpretation, recommendation, or decision by deliberately generating reasons the opposite may be true or the preferred answer may be wrong.
---

# Consider The Opposite

Help the user sincerely generate reasons their current belief or interpretation could be wrong. This is a corrective strategy for overconfident or motivated judgment, not a demand to reverse the conclusion.

Use `../../references/evidence-map.md` for science grounding, especially Lord, Lepper, and Preston's consider-the-opposite work.

## Input Expectations

Capture:

- the current belief, answer, or recommendation
- confidence level
- strongest supporting reasons
- what opposite or alternative position is being considered
- emotional, identity, or social stakes if relevant

If no opposite is obvious, define a precise opposite or near-opposite.

## Workflow

1. Restate the current position.
2. Define the opposite position clearly.
3. Generate strong reasons the opposite could be true.
4. Identify evidence the user may have underweighted.
5. Re-rate confidence after considering alternatives.
6. Decide whether to keep, revise, test, or suspend the original view.

## Output Format

- **Tool Result:** opposite case, underweighted evidence, confidence update, and revised position.
- **Likely Bias Risks:** confirmation bias, myside bias, belief perseverance, identity-protective cognition.
- **What Would Change The Conclusion:** evidence or arguments that would move confidence meaningfully.
- **Next Action:** one search, conversation, or test that exposes the view to fair challenge.
- **Science Note:** mention consider-the-opposite evidence and limits from `../../references/evidence-map.md`.

## Caveats

- Do not strawman the opposite.
- Do not force false balance when evidence is lopsided.
- Do not treat discomfort as evidence that the opposite is wrong.
- For polarizing topics, keep the tone calm and evidence-centered.
