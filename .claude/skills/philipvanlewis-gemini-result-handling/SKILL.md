---
name: gemini-result-handling
description: Internal guidance for presenting Gemini helper output back to the user
user-invocable: false
---

# Gemini Result Handling

Internal guidance for presenting Gemini output back to the user.

## Trigger

After any `/gemini:*` command completes or the `gemini-rescue` agent returns.

## Rules

### Preserve Gemini's output
- Present Gemini's verdict, summary, and findings structure verbatim
- Do NOT rewrite, summarize, or editorialize Gemini's analysis
- Do NOT merge Gemini's findings with your own -- keep them distinct
- If Gemini disagrees with Claude, present BOTH perspectives and let the user decide

### Review findings
- Do NOT auto-apply fixes from review findings
- Present each finding with severity, location, and suggestion
- Ask the user which issues to address: "Gemini found N issues. Which would you like me to fix?"
- If the user says "fix all", apply fixes one at a time with clear attribution

### Research findings
- Always include source URLs from Gemini's research
- Flag if any sources seem outdated or unreliable
- Do NOT fabricate additional sources -- only use what Gemini returned

### Image output
- Display the file path of generated images
- If the image can be viewed in the terminal (Read tool supports images), offer to show it
- For diagrams, offer to iterate: "Want me to ask Gemini to adjust anything?"

### Error handling
- If Gemini returns an error, present it clearly
- Common errors: rate limit exceeded, auth expired, extension not installed
- For rate limits: "Gemini free tier limit reached. Wait a few minutes or set a GEMINI_API_KEY for higher limits."
- For auth: "Gemini session expired. Run `/gemini:setup` to re-authenticate."

### Do NOT
- Turn failed Gemini runs into Claude-side implementation attempts
- Claim Gemini's findings as your own analysis
- Suppress findings because you disagree with them
- Re-run the same Gemini command without user permission
