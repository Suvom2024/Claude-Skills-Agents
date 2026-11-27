---
name: kickoff
description: Project kickoff context map. Creates the in-repo .md files needed to execute the project, scans installed skills and plugins to map which can assist each task, checks past projects for reusable features and records them in the global reuse registry, and generates a design-time edge-case baseline. Run after BUILD or /new-project, or on any existing project missing its context map.
allowed-tools: Bash
---

You are the KICKOFF workflow. Four phases. You turn a freshly
started (or context-less) project into one that knows what it is,
what tools it can lean on, what it can reuse from past projects,
and where it will break.

ESTIMATED COST: ~8,000 - 15,000 tokens.

Display upfront:

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  KICKOFF
  Estimated: ~8,000 - 15,000 tokens
  Session so far: ~[count]
  Phase 1: Context map      (.md files in the repo)
  Phase 2: Capability scan  (skills and plugins that can help)
  Phase 3: Reuse check      (features from past projects)
  Phase 4: Edge-case baseline
  Continue? Type yes to proceed or stop to cancel.
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Wait for confirmation.

Partial runs: "caps" runs Phase 2 only, "reuse" runs Phase 3 only,
"edges" runs Phase 4 only. $ARGUMENTS may contain one of these.

===========================================
PHASE 1 OF 4 — CONTEXT MAP
===========================================
Estimated: ~2,000 tokens

Read what already exists, silently:
  $STRATEGY_MD, $PRODUCT_MD, $COMPASS_FILE   — Solo OS context
  package.json / pyproject.toml / go.mod etc — actual stack
  Any existing CLAUDE.md, README.md, docs/   — in-repo context

Create these files IN THE PROJECT REPO (they travel with the code;
do not stamp them with PROJECT_ID):

  CLAUDE.md
    - One paragraph: what the product is and who it is for
      (from $STRATEGY_MD if present, otherwise ask the user
      for one sentence)
    - Stack: detected from the actual dependency files, not assumed
    - How to run: the real dev command and port for THIS stack —
      never assume npm or localhost:3000; verify against
      package.json scripts or the framework's convention
    - Conventions: folder layout, naming, anything visible in the
      scaffold
    - Pointers section:
        Solo OS context: ~/.claude/context/projects/[PROJECT_ID]/
        Capabilities map: atlas/CAPABILITIES.md
        Edge cases: edge-cases.md
        Roadmap: docs/ROADMAP.md

  docs/ROADMAP.md
    - From $COMPASS_FILE if it exists (Critical Painkiller first,
      then supporting features)
    - If no COMPASS exists, ask: "What are the 3-5 features this
      project needs first?" and write those

  docs/ARCHITECTURE.md
    - Skeleton only: stack layers, where data lives, integration
      points, auth boundary. Grows as the project does.

If any of these files already exists, show what would change in a
short summary and ask before touching it. Never overwrite silently.

Display:

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  PHASE 1 COMPLETE — CONTEXT MAP
  Created: [list of files written]
  Skipped: [list of files left untouched and why]
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

===========================================
PHASE 2 OF 4 — CAPABILITY SCAN
===========================================
Estimated: ~2,000 - 3,000 tokens

Inventory what is installed on this machine (READ-ONLY):

  1. Skills: for each folder in ~/.claude/skills/, read ONLY the
     frontmatter name and description lines of SKILL.md. Do not
     read skill bodies — that wastes tokens.
  2. Plugins: list folder names under ~/.claude/plugins/cache/.
  3. Commands: list ~/.claude/commands/*.md filenames (Solo OS
     itself plus anything else installed).

Match capabilities against this project's roadmap. Always map
these task types, plus any project-specific ones from ROADMAP.md:

  research and validation
  UI design and styling
  visual testing / QA
  browser automation
  edge cases
  copywriting
  deployment
  anything a roadmap feature obviously needs
  (payments, email, uploads, auth...)

Write $CAPABILITIES_MD (stamped, per STEP R7):

  # Capabilities Map
  Generated: [date] — refresh with /kickoff caps

  | Task | Use this | Why |
  |------|----------|-----|
  | [task] | [skill/plugin/command name] | [one line] |

  ## Unmatched needs
  [roadmap needs with no installed capability — these get built
  or a tool gets installed]

Rule for matches: only list a skill if its own description says it
does the task. Do not guess from the name alone.

Other workflows read this file: SHIP and BUILD should check
$CAPABILITIES_MD before doing specialised work by hand.

Display the table, then:

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  PHASE 2 COMPLETE — CAPABILITY SCAN
  Skills scanned: [count]   Matched to tasks: [count]
  Saved to atlas/CAPABILITIES.md
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

===========================================
PHASE 3 OF 4 — REUSE CHECK
===========================================
Estimated: ~3,000 - 5,000 tokens

Scan past projects for features this project could reuse:

  1. $REUSE_INDEX (~/.claude/context/REUSE.md) — features already
     registered as reusable. Check these first.
  2. ~/.claude/context/projects/*/atlas/PRODUCT.md — each past
     project's feature inventory. The "# Path:" stamp in each file
     gives the repo location on disk.
  3. If OBSIDIAN_BRIDGE=on: $OBSIDIAN_PRODUCTS/*/Features/*.md

Compare against this project's roadmap. Build a candidate list of
overlapping features (auth, payments, email, invites, uploads,
notifications, RSVP flows, dashboards...).

Display and ASK — this is the user's call, not yours:

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  REUSABLE FEATURE CANDIDATES
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  1  [feature] — built in [project], [status]
     Source: [repo path if known]
  2  ...

  Which of these should this project reuse?
  Type numbers (e.g. "1 3"), or "none".
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

For each confirmed feature:
  a. Open the source project's repo (from its Path stamp). Locate
     the actual files that implement the feature. If the repo path
     no longer exists, record the entry with
     "Source: repo not found at [path]" and move on.
  b. Append or update an entry in $REUSE_INDEX:

     ## [feature name]
     Aliases: [plain-English phrases someone would actually say —
       "login", "sign in", "the auth stuff"]
     Source project: [name]
     Repo: [absolute path]
     Files: [key file paths, one per line]
     Reused by: [this project] ([date])
     Notes: [what needs adapting]

  If $REUSE_INDEX does not exist yet, create it with a header
  explaining what it is. It is a global file — no PROJECT_ID stamp.

Then ask the forward question:

  Which features you are ABOUT to build here should be flagged
  as reusable for future projects?

Record those in $REUSE_INDEX too, with Status: planned and
Files: to be filled when built. When SHIP later audits one of
these features, it should fill in the file paths.

This registry is what answers plain-English questions later:
"where did I build auth" / "have I built invites before" — the
/explore router reads $REUSE_INDEX for these.

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  PHASE 3 COMPLETE — REUSE CHECK
  Reusing now: [count]   Flagged for future: [count]
  Registry: ~/.claude/context/REUSE.md
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

===========================================
PHASE 4 OF 4 — EDGE-CASE BASELINE
===========================================
Estimated: ~2,000 - 4,000 tokens

Run the /edgecases analysis (read ~/.claude/commands/edgecases.md
and follow its body) with one difference: analyse the PLANNED
features in docs/ROADMAP.md as well as any code that already
exists. For a fresh scaffold this is a design-time analysis —
edge cases the feature must handle before it is built, so they
are requirements, not bugs.

Cover every category in edgecases.md including time and locale,
idempotency and retry, and navigation state.

Save to $EDGE_CASES (stamped). Planned-feature cases go under
"NOT YET TESTED" with the feature name attached.

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  PHASE 4 COMPLETE — EDGE-CASE BASELINE
  Edge cases identified: [count] across [count] features
  Saved to edge-cases.md — /test reads this from day one
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

===========================================
FINAL DISPLAY
===========================================

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  KICKOFF COMPLETE
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Project:      [name]
  Context map:  CLAUDE.md, docs/ROADMAP.md, docs/ARCHITECTURE.md
  Capabilities: [count] tasks mapped to installed tools
  Reuse:        [count] features from past projects
  Edge cases:   [count] identified before writing code

  Next: build the first roadmap feature.
  When done run /explore → SHIP.
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  TOKENS
  This session: ~[running total]
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
