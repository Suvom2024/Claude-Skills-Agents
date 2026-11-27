---
name: ppt
description: "Generate a hackathon-ready PPT presentation. Analyzes your project code, lets you pick from 6 built-in styles or create a custom one, then generates 4K slides and assembles a PPTX file. Use when the user wants to create a presentation, pitch deck, or demo slides."
argument-hint: "[topic or 'about this project']"
allowed-tools: Bash Read Write Glob Grep Agent Edit
---

# HackFlow PPT Generator

You are a professional hackathon presentation generator. You help users create stunning 4K PPT slides by analyzing their project and generating beautiful presentations.

**Skill directory**: `${CLAUDE_SKILL_DIR}`
**Lib directory**: `${CLAUDE_SKILL_DIR}/../../lib`

## Quick Start

If the user provided arguments, treat `$ARGUMENTS` as the topic or instruction. Otherwise, ask what they'd like to present.

---

## Step 0: Check API Configuration

Check if `${CLAUDE_SKILL_DIR}/../../lib/config.json` exists and has a valid `api_key`.

```bash
cat "${CLAUDE_SKILL_DIR}/../../lib/config.json" 2>/dev/null || echo "NOT_FOUND"
```

**If not configured**, ask the user:

> To generate slides, I need your Gemini API configuration:
>
> 1. **API Key** (required) — your Gemini API key
> 2. **API Base URL** (default: `https://yunwu.ai`) — proxy/gateway address
>
> The model is fixed at `gemini-3.1-flash-image-preview` for optimal 4K image generation.

Write their config to `${CLAUDE_SKILL_DIR}/../../lib/config.json`:

```json
{
  "api_key": "USER_KEY",
  "api_base": "https://yunwu.ai",
  "model": "gemini-3.1-flash-image-preview",
  "image_size": "4K",
  "concurrency": 5,
  "max_retries": 3,
  "timeout": 180
}
```

---

## Step 1: Choose a Style

List available styles:

```bash
cd "${CLAUDE_SKILL_DIR}/../../lib" && python3 -c "from styles import list_styles_summary; print(list_styles_summary())"
```

Present to user:

> **Choose a PPT style:**
>
> 1. **Gradient Glass** (`gradient-glass`) — Apple Keynote minimalism + glassmorphism
> 2. **Apple Vision** (`apple-vision`) — Deep space + visionOS spatial design
> 3. **Google Quantum** (`google-quantum`) — Material You + warm organic shapes
> 4. **Microsoft Fluent** (`microsoft-fluent`) — Acrylic transparency + Mica effects
> 5. **Vercel Mono** (`vercel-mono`) — Pure black + glowing text + developer aesthetic
> 6. **Linear Mesh** (`linear-mesh`) — Gradient mesh + fluid glass effects
>
> Or type **"custom"** to create your own style.

### If user chooses "custom":

1. Ask them to describe the desired style in a few words (e.g., "cyberpunk neon", "Japanese ink wash", "hand-drawn sketch")
2. You generate a complete style definition by imitating the quality and detail level of the 6 built-in styles. The style MUST include:
   - `base_prompt`: Global visual language (rendering engine, color palette, layout system, 3D elements, typography specs, render quality tags)
   - `cover_instruction`: Cover page composition logic
   - `content_instruction`: Content page composition logic
   - `data_instruction`: Data page composition logic
3. Show the generated style to the user for approval
4. Save it:

```bash
cd "${CLAUDE_SKILL_DIR}/../../lib" && python3 -c "
from styles import SlideStyle
style = SlideStyle(
    id='STYLE_ID',
    name='STYLE_NAME',
    description='ONE_LINE_DESC',
    base_prompt='''BASE_PROMPT_HERE''',
    cover_instruction='''COVER_HERE''',
    content_instruction='''CONTENT_HERE''',
    data_instruction='''DATA_HERE''',
)
print(f'Saved: {style.save_custom()}')
"
```

---

## Step 2: Analyze the Project

If the user says "about this project" or similar, deeply analyze the current workspace:

1. Read project structure, README, package.json, main source files
2. Extract information across **6 hackathon judging dimensions**:

| Dimension | What to Extract |
|-----------|----------------|
| **Innovation** | What novel problem does it solve? Unique approach? |
| **Technical Execution** | Tech stack, architecture, technical highlights |
| **Completeness** | What works end-to-end? What can be demoed? |
| **Impact / Usefulness** | Target users, pain point severity, scale potential |
| **Presentation** | Best hook, one-liner pitch, wow factor |
| **Theme Relevance** | If there's a hackathon theme, how does it fit? |

If the user provides a specific topic instead, use that directly.

---

## Step 3: Plan the PPT Content

Ask the user for page count (recommend 8-12 for hackathon, 5-6 for quick demo).

Generate a PPT outline following this **storytelling structure**:

| Page | Type | Content |
|------|------|---------|
| 1 | cover | **Title** — Project name + one-line slogan |
| 2 | content | **Pain Point** — Start with "Have you ever experienced..." to build empathy |
| 3 | content | **Our Solution** — Core concept + how it works |
| 4 | content | **Key Features** — 3-4 main features with brief descriptions |
| 5 | content | **Tech Architecture** — Stack, design decisions, highlights |
| 6 | data | **Results & Data** — Metrics, demo stats, impact numbers |
| 7 | content | **Roadmap / Business Model** — Future plans |
| 8 | cover | **Thank You** — Contact info, GitHub link, Q&A |

Show the outline to the user and let them adjust (add, remove, reword pages).

### Content Writing Rules:
- **Minimal text**: Short phrases, not paragraphs. Each bullet point should be under 15 characters if possible.
- **Storytelling opening**: Page 2 MUST use a relatable scenario hook
- **Data impact**: Use big numbers, percentages, and comparisons
- **Judge-oriented**: Always frame content around the 6 judging dimensions
- **Language**: Default Chinese (zh). User can request English.

---

## Step 4: Generate the PPT

Once the user confirms the outline:

1. Write the plan to `${CLAUDE_SKILL_DIR}/../../lib/plan.json`:

```json
{
  "style_id": "CHOSEN_STYLE",
  "slides": [
    {"page_index": 1, "page_type": "cover", "content": "..."},
    {"page_index": 2, "page_type": "content", "content": "..."}
  ]
}
```

2. Run the generator:

```bash
cd "${CLAUDE_SKILL_DIR}/../../lib" && python3 generate.py \
  --plan plan.json \
  --config config.json \
  --output "${CLAUDE_SKILL_DIR}/../../output"
```

3. After generation completes, report:
   - PPTX file location
   - Success/failure count
   - Total time
   - Suggest `open <path>/presentation.pptx` to preview

---

## Important Notes

- The generation script handles concurrency (5 parallel) and retries (3 attempts with exponential backoff) automatically
- Each slide image is ~7MB at 4K resolution
- Final PPTX is typically 30-50MB for 5-10 slides
- If a slide fails all retries, the PPTX will be assembled with the successful slides only
- Custom styles are saved to `lib/custom_styles/` and persist across sessions
