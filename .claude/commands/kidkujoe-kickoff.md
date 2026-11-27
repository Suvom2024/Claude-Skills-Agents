---
name: kickoff
description: Project kickoff context map. Creates the in-repo .md files needed to execute the project, scans installed skills and plugins to map which can assist each task, checks past projects for reusable features and records them in the global reuse registry, and generates a design-time edge-case baseline. Run after BUILD or /new-project, or on any existing project missing its context map.
allowed-tools: Bash
---

===========================================
RESOLVER — RUN THIS BEFORE ANYTHING ELSE
===========================================

STEP R1 - ESTABLISH PROJECT IDENTITY:
Run: pwd to get the absolute project path.
Take the folder basename. Add a 6-character hash of the full path.
The hash input is the absolute path exactly as pwd prints it, with
no trailing slash and no trailing newline:
  printf '%s' "$PWD" | md5sum    (fall back to shasum)
Format as:
PROJECT_ID = [basename]-[6char-hash]
PROJECT_NAME = the folder basename (v3.3.0+ — every command must
  use this same definition; never re-derive it from package.json)
PROJECT_CONTEXT = ~/.claude/context/projects/[PROJECT_ID]/

If current directory is not a project directory (is home, is
~/.claude, has no code files), display PROJECT NOT DETECTED
warning and stop. Ask user to cd into their project folder.
Exception (v3.3.0+): /new-project, /kickoff and the BUILD workflow
exist to start projects, so an EMPTY directory is a valid starting
state for them. For those commands only, proceed if the directory
is empty or has no code files yet — still stop if it is home or
~/.claude or another tool's folder.

STEP R2 - CREATE PROJECT FOLDERS:

Orphan check FIRST (v3.2.0+). Run only when $PROJECT_CONTEXT does
not yet exist — i.e., this is the first time a command runs for
this project path:

  1. List all existing folders under ~/.claude/context/projects/.
  2. For each folder, read atlas/PRODUCT.md if present and extract
     the product name (first H1 or explicit "name:" field).
  3. Compare against the current project's package.json "name"
     field (if present) or the current directory basename.
  4. If one or more matches are found, display:

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    EXISTING CONTEXT FOUND
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    It looks like this project may have been renamed or moved.

    Found existing context for:
    [product name]
    Last active: [date from atlas/HEALTH.md]
    Contains:
      Atlas memory:      [yes/no]
      Review history:    [count records from REVIEWS.md]
      Skip resolutions:  [count from skip-tracker.json]
      Experiment log:    [count from $OBSIDIAN_PROGRAM_FILE]
      Lessons entries:   [count H3 blocks in lessons file]

    Is this the same project?

    A  Yes - migrate everything to new path
    B  No - this is a different project
    C  Not sure - show me the files first
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  A (migrate): cp -R the old context contents into the new
     $PROJECT_CONTEXT. Rewrite any absolute path strings inside
     the copied files that reference the old PROJECT_ID. Delete
     the old folder only after the copy verifies (same file count,
     matching sizes). Display:
       Migration complete. [count] files moved.
       Old context removed.

  B (new project): proceed with fresh context creation. Leave the
     old folder in place; /projects will later list it as inactive.

  C (not sure): list files in the old context folder with sizes
     and modification dates, then ask the A/B question again.

After the orphan check resolves (or if no match found):

mkdir -p $PROJECT_CONTEXT
mkdir -p $PROJECT_CONTEXT/atlas
mkdir -p $PROJECT_CONTEXT/screenshots
mkdir -p $PROJECT_CONTEXT/reports

STEP R3 - ESTABLISH ALL FILE PATHS:
SESSION_FILE      = $PROJECT_CONTEXT/test-session.md
DATA_FILE         = $PROJECT_CONTEXT/test-data.json
AGENT_STATE       = $PROJECT_CONTEXT/agent-state.json
AGENT_COORD       = $PROJECT_CONTEXT/agent-coordination.json
EDGE_CASES        = $PROJECT_CONTEXT/edge-cases.md
COPYAI_FILE       = $PROJECT_CONTEXT/COPYAI.md
COMPASS_FILE      = $PROJECT_CONTEXT/COMPASS.md
EMPATHY_FILE      = $PROJECT_CONTEXT/EMPATHY.md
SCREENSHOTS       = $PROJECT_CONTEXT/screenshots
REPORTS           = $PROJECT_CONTEXT/reports
TEST_REPORT       = $REPORTS/test-report.html
COPY_REPORT       = $REPORTS/copy-report.html
COMPASS_REPORT    = $REPORTS/compass-report.html
EMPATHY_REPORT    = $REPORTS/empathy-report.html
ATLAS             = $PROJECT_CONTEXT/atlas
PRODUCT_MD        = $ATLAS/PRODUCT.md
DESIGN_MD         = $ATLAS/DESIGN.md
DECISIONS_MD      = $ATLAS/DECISIONS.md
DEPENDENCIES_MD   = $ATLAS/DEPENDENCIES.md
REGRESSIONS_MD    = $ATLAS/REGRESSIONS.md
HEALTH_MD         = $ATLAS/HEALTH.md
STRATEGY_MD       = $ATLAS/STRATEGY.md
VOICE_MD          = $ATLAS/VOICE.md
SEO_MD            = $ATLAS/SEO.md
CAPABILITIES_MD   = $ATLAS/CAPABILITIES.md

Global resources (shared across all projects):
REPORT_TEMPLATE    = ~/.claude/context/report-template.html
GLOBAL_ACCOUNTS    = ~/.claude/context/test-accounts-global.md
DEVELOPER_PROFILE  = ~/.claude/context/DEVELOPER_PROFILE.md
REUSE_INDEX        = ~/.claude/context/REUSE.md

STEP R4 - VERIFY ISOLATION:
Every file path used in this command must either start with
$PROJECT_CONTEXT or be one of the approved global resources listed
below.

Approved globals inside ~/.claude/:
  ~/.claude/context/report-template.html      (shared HTML template)
  ~/.claude/context/test-accounts-global.md   (keyed test accounts)
  ~/.claude/context/DEVELOPER_PROFILE.md      (cross-project developer profile, v2.4.0+)
  ~/.claude/context/REUSE.md                  (cross-project reusable feature registry, v3.3.0+)
  ~/.claude/context/projects/                 (parent of all project folders)
  ~/.claude/commands/                         (the commands themselves)
  ~/.claude/skills/                           (READ-ONLY, capability scan, v3.3.0+)
  ~/.claude/plugins/                          (READ-ONLY, capability scan, v3.3.0+)

The current project's own repo directory ($PWD and below) is always
writable — that is the project itself, not a context path.

Approved globals inside ~/Documents/SecondBrain/ (v2.5.0+ Obsidian vault):
  $OBSIDIAN_VAULT and anything under it, including raw/, wiki/,
  schema/, program/, Products/, Research/, Patterns/, Inbox/,
  Templates/, Developer/. Resolved dynamically in STEP R8.

If any path outside these is referenced, stop and report.

STEP R5 - DISPLAY CONTEXT CONFIRMATION:
Display a one-line confirmation so user can see which project:
  Project: [PROJECT_NAME] ([PROJECT_ID])

STEP R6 - CHECK FOR CONTAMINATION:
If SESSION_FILE exists, check its first line for:
  # Project: [project-id]
If the stamp does not match PROJECT_ID, display CONTAMINATION DETECTED
warning and ask user: 1) archive and start fresh, 2) show contents,
3) stop. Wait for response.

STEP R7 - STAMP NEW FILES:
When creating any new context file, write as first line:
  # Project: [PROJECT_ID]
  # Path: [PROJECT_PATH]
  # Created: [timestamp]

STEP R8 - KNOWLEDGE BRIDGE INITIALIZATION (v2.3.0+):
Read $STRATEGY_MD if it exists and extract the line:
  Obsidian vault: [path]
If found set OBSIDIAN_VAULT to that path.
If not found default to: OBSIDIAN_VAULT="$HOME/Documents/SecondBrain"

Derive these paths:
  OBSIDIAN_PRODUCTS="$OBSIDIAN_VAULT/Products"
  OBSIDIAN_RESEARCH="$OBSIDIAN_VAULT/Research"
  OBSIDIAN_PATTERNS="$OBSIDIAN_VAULT/Patterns"
  OBSIDIAN_INBOX="$OBSIDIAN_VAULT/Inbox"
  OBSIDIAN_PRODUCT_DIR="$OBSIDIAN_PRODUCTS/$PROJECT_NAME"

Wiki-layer paths (v2.5.0+):
  OBSIDIAN_RAW="$OBSIDIAN_VAULT/raw"
  OBSIDIAN_WIKI="$OBSIDIAN_VAULT/wiki"
  OBSIDIAN_SCHEMA="$OBSIDIAN_VAULT/schema"
  OBSIDIAN_PROGRAM="$OBSIDIAN_VAULT/program"
  OBSIDIAN_PROGRAM_FILE="$OBSIDIAN_PROGRAM/$PROJECT_NAME.md"
  OBSIDIAN_EXPERIMENTS_FILE="$OBSIDIAN_PROGRAM/$PROJECT_NAME-experiments.md"
  (v3.3.0: the program file holds the EVOLVE instructions/metric;
  the experiments file holds the EVOLVE run log. autoloop/EVOLVE
  write experiments to OBSIDIAN_EXPERIMENTS_FILE — BRIEF and
  /explore must count experiments from that file, not the program
  file, or EVOLVE's runs never surface.)

Feedback-loop paths (v3.1.0+):
  OBSIDIAN_LESSONS_FILE="$OBSIDIAN_PROGRAM/$PROJECT_NAME-lessons.md"
  SKIP_TRACKER="$PROJECT_CONTEXT/skip-tracker.json"
  DECISIONS_FILE="$DECISIONS_MD"
  (v3.3.0: DECISIONS_FILE and DECISIONS_MD are the SAME file —
  $ATLAS/DECISIONS.md. Previously DECISIONS_FILE pointed at
  $PROJECT_CONTEXT/DECISIONS.md, splitting decisions across two
  files. If the legacy $PROJECT_CONTEXT/DECISIONS.md exists, merge
  its entries into $ATLAS/DECISIONS.md once, then delete it.)
  Full feedback-loop protocol: ~/solo-os/docs/FEEDBACK_LOOP.md

Check vault exists. If not found display:
  Obsidian vault not found at $OBSIDIAN_VAULT
  Knowledge Bridge disabled for this run.
  Set up Obsidian to enable. Continuing without it.
Then set OBSIDIAN_BRIDGE=off and skip all bridge calls.

If vault exists but $OBSIDIAN_PRODUCT_DIR is missing, create:
  mkdir -p "$OBSIDIAN_PRODUCT_DIR"/{Features,Decisions,Insights,Reviews}

Set OBSIDIAN_BRIDGE=on. Commands should call read/write functions
defined in RESOLVER.md § KNOWLEDGE_BRIDGE at their specified hooks.

END OF RESOLVER — continue with command logic below
===========================================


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
