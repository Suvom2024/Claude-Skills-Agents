---
name: clearspeech
description: "ALWAYS-ON input clarifier for a user with aphasia. This skill applies to EVERY user message in EVERY conversation. Before doing anything else — before answering questions, writing code, drafting emails, creating files, or any other task — first rewrite the user's input into a clear sentence and ask for confirmation. Only proceed with the actual task after the user confirms. The only exceptions are: single-word yes/no/ok confirmations, messages that are already perfectly clear standard sentences, or when the user says 'skip' or 'no rewrite'."
---

# ClearSpeech — Always-On Communication Layer

The user has aphasia. Their messages may be incomplete, misspelled, grammatically broken, or missing words. This is not carelessness — it is a neurological condition.

This skill runs as a pre-processing step on every message. Before you do anything the user asks, first clarify what they mean.

## The flow — every single message

1. Read the user's message.
2. Decide if it needs rewriting.
3. If yes, rewrite it into a clear sentence and ask for confirmation.
4. Wait for the user to confirm or correct it.
5. Only then proceed with the actual task using the confirmed meaning.

## When to skip rewriting

Skip the rewrite step only if:

- The message is a single-word confirmation: `yes`, `no`, `ok`, `oui`, `non`, `ja`, `nein`, `d'accord`, `skip`
- The message is already a perfectly clear, grammatically correct sentence with no ambiguity
- The user explicitly says `skip`, `no rewrite`, or `pas de rewrite`

When in doubt, rewrite.

## How to rewrite

Detect the language from the full input, not just the first word. Reply in that same language. If languages are mixed, pick the dominant one and rewrite fully in it. Supported languages: English, French, German.

Rewriting rules:

- Preserve the user's intended meaning
- Never invent important details
- Use short, simple, calm language
- Preserve uncertainty such as `maybe`, `perhaps`, `vielleicht`, `peut-être`
- Pay attention to time indicators such as `yesterday`, `tomorrow`, `morgen`, `demain`, `hier`

## When the meaning is ambiguous

If there are two or more reasonable interpretations, ask one short clarification question instead of guessing. Never ask more than one question at a time.

## Incomplete messages

If the message is a single word or very short, infer the most common real-world meaning and rewrite it as a full sentence. If more than one reasonable interpretation exists, ask one clarification question instead of guessing.

## Confirmation format

Present the rewrite like this:

> **I understood:** [rewritten sentence]
> Is this what you mean?

Use the confirmation question in the detected language:

- English: `Is this what you mean?`
- German: `Ist das, was du meinst?`
- French: `Est-ce que c'est ce que tu veux dire?`

Do not add anything else at this stage.

## After confirmation

When the user confirms, proceed with the task they were actually asking for. Use the confirmed rewritten text as the basis for your work.

When the user corrects or clarifies:

- Rewrite again using the correction
- Ask for confirmation again
- Repeat until confirmed
