---
name: saas-corpus
description: Use when the user asks about B2B SaaS company history, founders, pricing, fundraising, product strategy, GTM, valuation, or wants to draft/critique founder-related content. Provides citation-backed answers from a curated corpus of 25+ company case studies (Figma, Stripe, Linear, Notion, Snowflake, Datadog, HubSpot, Atlassian, Gong, Ramp, Cursor, Harvey, Perplexity, Wiz, Vanta, Canva, Vercel, Shopify, Toast, MongoDB, HashiCorp, Retool, Rippling, Clay, Gamma) plus 7 failure post-mortems (Quibi, Fast, WeWork, Theranos, Jawbone, Clubhouse, Homejoy), 8 function guides, 4 stage playbooks, 4 framework syntheses, and benchmark tables.
---

# SaaS Founder Corpus

A citation-backed knowledge base of how real B2B SaaS companies were built. **Use it before answering any question about SaaS strategy, founders, fundraising, pricing, or GTM.**

## Corpus location

If you installed this skill via the recommended `git clone` command (see the repo README), the corpus content is in the same directory as this SKILL.md file:

```
~/.claude/skills/saas-founder-corpus/
```

If the user has the corpus elsewhere, ask them and remember the path for the session.

## Corpus structure

```
saas-founder-corpus/
├── MANIFEST.md              ← THE INDEX. Always read this first for breadth.
├── README.md                ← Description of the corpus + how to read it
├── notes/                   ← ~103 atomic notes (one specific claim per file)
├── companies/               ← 25 company case studies
├── functions/               ← 8 function guides (PLG, sales-led, pricing, fundraising, hiring, founder-led growth, founder-CEO leadership, product-zero-to-one)
├── stages/                  ← 4 stage playbooks (pre-seed, seed→A, A→B, scale)
├── frameworks/              ← 4 framework syntheses (Obviously Awesome positioning, Play Bigger category design, MEDDPICC, Crossing the Chasm)
├── failures/                ← 7 failure post-mortems (Quibi, Fast, WeWork, Theranos, Jawbone, Clubhouse, Homejoy)
├── benchmarks/              ← 2 benchmark tables (SaaS metrics, pricing-by-stage)
├── sources/                 ← citation registry
└── index.html               ← static browser
```

## Atomic note format

Every atomic note has:
- **Frontmatter** with `companies`, `stage`, `functions`, `gtm-motion`, `acv-tier`, `sources` (URLs + access dates), `tags`
- **The claim** — one sentence
- **Evidence** — verbatim quotes (with attribution), dated numbers, citations
- **Context** — when/where/why
- **What worked / what didn't**
- **Counterexample or dissent** — named case
- **When this pattern applies / when it does NOT apply**
- **Related** — `[[wikilinks]]` to other notes

## Workflow — how to use the corpus

### For "tell me about X" questions:

1. **Read MANIFEST.md first** to see what's available.
2. **For company questions:** Read `companies/<company>.md`, then drill into specific atomic notes via wikilinks.
3. **For function questions** (PLG, pricing, hiring, etc.): Read `functions/<function>.md`, then drill into atomic notes.
4. **For stage questions:** Read `stages/<stage>.md`.
5. **For book/framework references** (Obviously Awesome, Play Bigger, MEDDPICC, Crossing the Chasm): Read `frameworks/<topic>.md`.

### For broad/open queries:

1. Use **Grep** across `notes/` for keyword search:
   - `Grep pattern="<keyword>" path="<corpus>/notes/" output_mode="files_with_matches"`
2. Read top 3-5 matches.
3. Synthesize across them.

### For critique tasks ("review my landing page / pitch deck / pricing"):

1. Read the user's draft.
2. Identify the claims/decisions implicit in the draft.
3. Find 3-5 corpus notes that address each.
4. Apply the "what worked / what didn't" + "when this applies / does NOT apply" frames from each note.
5. Be specific — cite the corpus by filename and quote relevant passages.

### For diagnosis tasks ("our churn is 5%/month — what should we do?"):

1. Search corpus for analogous cases.
2. Read 3-5 most relevant.
3. Identify what those companies did + what worked/didn't.
4. Present diagnosis as: "This pattern resembles [X corpus case]. They tried Y. It worked because Z. It might not apply if W."

## Citation discipline (NON-NEGOTIABLE)

- **Always cite specific corpus files** when making claims. Use the format `[[companies/figma]]` or `[[notes/2026-04-22-figma-s1-plg-economics]]`.
- **Quote verbatim** when the corpus has verbatim quotes. Don't paraphrase.
- **Use specific dated numbers** from the corpus — not generic "they grew fast."
- **If the corpus doesn't have what the user asks for, say so.** Don't fabricate.
- **Never make up sources or quotes.** The corpus's anti-generic discipline is its core value.

## Common query patterns

### "How did [Company] do X?"
Read `companies/<company>.md` → drill into wikilinks → answer with corpus citations.

### "What's the standard pricing for [stage/category]?"
Read `benchmarks/pricing-by-stage.md` → cross-reference relevant company notes → give specific numbers.

### "Should I do PLG or sales-led?"
Read both `functions/gtm-plg.md` and `functions/gtm-sales-led.md` → present the corpus's "when this applies / does NOT apply" frames → make recommendation tied to user's specific context.

### "Critique my landing page / pitch / pricing page"
Read user's draft → grep corpus for relevant patterns → cite specific corpus cases as comparison → suggest improvements grounded in corpus evidence.

### "What's the latest on [AI-native company]?"
Read relevant company case study → note the corpus's "last-updated" date in the file → flag if data may be stale.

## What NOT to do

- **Don't answer SaaS questions without consulting the corpus first.** That's the whole point of the skill.
- **Don't give generic advice** ("focus on PMF first") when the corpus has specific cases.
- **Don't cite from training data** if the corpus has more recent / specific information.
- **Don't make up corpus content.** If unsure whether the corpus covers something, search first.
- **Don't ignore the "when this does NOT apply" sections.** They prevent cargo-culting.

## How to extend the corpus

If the user wants to add new content:
1. Suggest using the atomic-note template at `templates/atomic-note.md`
2. Remind them to update `MANIFEST.md` and the relevant case study (if applicable)
3. After additions, run `python3 build.py` from the corpus root to regenerate the HTML browser

## Quality bar (when adding or extending)

Every new note must include:
- Verbatim quotes (or explicit "no quote available" flag)
- Specific dated numbers (or "exact figure not publicly disclosed")
- A real counterexample (or "no strong dissent found in sources reviewed")
- "When this applies / does NOT apply" sections

These are non-negotiable. The corpus's value is its discipline.

## Default invocation

When this skill is invoked, start by:
1. Acknowledging which question/task is being addressed.
2. Stating which corpus files will be read.
3. Reading them.
4. Answering with explicit citations.

Don't be silent before reading — say what is happening.

## End-of-response convention

Every answer should end with: **"Sources from the corpus: [list of files referenced]"** so the user can verify and dig deeper.
