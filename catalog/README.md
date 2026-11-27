# Skills & Plugins Catalog (snapshot: 2026-11-27)

This folder indexes **every public Agent Skill and Claude Code plugin we could find**. The most important ones are
also vendored as full folders into `.claude/skills`, `.claude/agents` and `.claude/commands`. Everything else is
listed here with its source, so nothing has to be cloned blindly.

| What | Count |
|------|------:|
| Source repositories scanned (GitHub + DOE GitLab) | 23,068 |
| Repositories containing skills / agents / commands / plugins | 21,536 |
| `SKILL.md` files seen | 940,583 |
| Exact duplicate copies removed (identical content) | 347,811 |
| **Unique skills in this catalog** | **590,966** |
| Claude Code plugin marketplaces found (`.claude-plugin/marketplace.json`) | 11,010 |
| Plugins listed in those marketplaces | 66,737 |
| Newly vendored into `.claude/` in this update | 46,930 skills · 4,466 agents · 4,355 commands |
| Not vendored because of malicious-looking patterns (`quarantined.tsv`) | 1,806 |

## Files

| File | Contents |
|------|----------|
| `skills/<a-z, 0-9>.tsv` | `name, repo, path, description, vendored_as`, sharded by the first character of the repo owner. `vendored_as` is set when the skill already lives in `.claude/skills/` |
| `vendored.tsv` | Every skill/agent/command added in this update: local name → source repo, path, commit, and why it was included |
| `plugins.tsv` | Every plugin in every marketplace found: name, marketplace repo, category, description, source |
| `marketplaces.tsv` | Every marketplace repo found, with its plugin count. Add one with `/plugin marketplace add <repo>` |
| `sources.tsv` | Every source repo, its last commit date, and its skill/agent/command counts |
| `quarantined.tsv` | Skills that matched malware or prompt-injection heuristics. **Do not install these without reading them** |
| `stats.json` | The numbers above, machine-readable |

Search and install from the catalog with `tools/install-skill.sh search <words>` and
`tools/install-skill.sh <owner/repo> <path>`. You can also ask Claude: the `skill-catalog-search` skill knows how.

## How the sources were found

1. **skills.sh**: the full public index, i.e. all 10,087 repositories in its sitemap, plus its top-20,000 skills ranked by installs and its "official publishers" page (532 vendor repos).
2. **Anthropic plugin marketplaces**: every plugin source in `anthropics/claude-plugins-official` (317 plugins) and `anthropics/claude-plugins-community` (2,280 plugins), plus all other `anthropics/*` repos.
3. **Other registries**: SkillsMP (popular skills and discovered repositories), claudemarketplaces.com (skills and plugins), and claudepluginhub.com (13,252 marketplaces, slugs resolved to GitHub repos).
4. **Curated lists**: 18 awesome-lists, including VoltAgent, ComposioHQ, travisvn, hesreallyhim, Sagargupta16, hotskillsdev, heilcheng, BehiSecc, skillmatic-ai, ccplugins and others (3,583 linked repos).
5. **Recent official releases found by web search**: `google/skills`, `google-deepmind/science-skills`, `nvidia/skills`, `openai/skills` and `openai/plugins`, `microsoft/*-skills`, `aws/agent-toolkit-for-aws`, DOE **Genesis Agent Skills** (`gitlab.osti.gov/genesis/genesis-skills`), Firebase Analytics skills, and others.

Each repository was shallow-cloned at its default branch HEAD on 2026-11-27. Every `SKILL.md`, `agents/*.md`,
`commands/**/*.md` and `.claude-plugin/*.json` was read from it.

## What was vendored vs. only indexed

All 590k skills would be several gigabytes and would swamp Claude's skill list, so only these were vendored as full folders:

- **Anthropic & government official**: all `anthropics/*` repos and DOE Genesis.
- **Official vendors**: the orgs on skills.sh's official-publisher list (Vercel, Cloudflare, Microsoft, Google, NVIDIA, AWS, Stripe, Supabase, Sentry, Datadog, HashiCorp, Hugging Face, Expo, Figma, Notion, etc.).
- **Anthropic marketplaces**: skills, agents and commands of every plugin in the official and community directories.
- **Adoption**: every skill in skills.sh's top 20,000 by installs and every SkillsMP / claudemarketplaces "popular" skill.

Before vendoring, each skill was deduplicated:

- **Exact duplicates** (same content as something already in the repo) were dropped.
- **Near-duplicates** (same name and at least 75% word overlap) were dropped.
- **Name collisions** with different content were prefixed with the owner or plugin, e.g. `anthropics-pptx`, `corporate-legal-customize`.

Files over 200 KB and skill folders over 2 MB were trimmed. Binaries, archives and media were never copied.
Plugin agents and commands that depend on `${CLAUDE_PLUGIN_ROOT}` (and so only work inside their plugin) were
indexed but not copied.

## Security screening

Every vendored file was scanned for:

- `curl | sh` from unknown hosts
- base64-decode-to-shell
- reverse shells
- paste-site payloads
- password-protected archives (the ClawHavoc pattern)
- credential/keychain harvesting
- Gatekeeper bypass
- hidden-from-user and prompt-injection instructions

Third-party matches were **quarantined**, not vendored. Matches in official vendor or Anthropic repos were reviewed as
false positives (e.g. security-review skills that *describe* reverse shells) and kept. Their flags are recorded in
`vendored.tsv`. Heuristics cannot prove a skill is safe: read scripts before running them.

## Coverage check

| Reference set | Size | Found here | Notes |
|---------------|-----:|-----------:|-------|
| skills.sh full repo index | 10,087 repos | 9,736 scanned | the 351 missing repos are deleted or private upstream |
| Anthropic official marketplace plugin repos | 228 | 227 | the 1 missing repo was unreachable |
| Anthropic community marketplace plugin repos | 2,114 | 2,029 | the 85 missing repos are deleted or private upstream |
| Awesome-list linked repos | 3,577 | 3,537 | the 40 missing are mostly deleted repos; many linked repos are not skill repos |
| claudepluginhub.com marketplaces (resolved) | 7,943 | 7,942 | |
| skills.sh top-20,000 skills (exact name match) | 20,000 | 18,205 | 293 are in deleted repos; most of the rest were renamed or merged upstream since skills.sh indexed them |
| claudemarketplaces.com skills | 2,523 | 2,450 | |
| SkillsMP popular skills | 8,434 | 6,188 | SkillsMP slugs are path-derived, so exact matching undercounts |

Every reachable repository in every index above was scanned. What remains uncovered falls into two groups:

- Repos deleted or made private upstream.
- Skills renamed since a registry last crawled them. These are present under their current name.

Skills that exist only in private repos, personal dotfiles never published to any registry, or the non-GitHub ClawHub
backend (which is mirrored in `openclaw/skills`, which *was* scanned) are outside what any public index can see.

## Refreshing

The pipeline that produced this snapshot is in `tools/refresh-pipeline/` (see its README). In outline:

1. Re-download the registry sitemaps and marketplace files listed above.
2. Shallow-clone each repo with `--filter=blob:none`.
3. Sparse-checkout `**/SKILL.md`.
4. Diff the results against `catalog/skills/*.tsv`.

## Delta re-check (same day, later)

Every source above was re-crawled and diffed against the snapshot:

- skills.sh sitemaps, SkillsMP, claudemarketplaces, claudepluginhub, and both Anthropic marketplaces.
- A HEAD comparison of all 625 official-vendor and Anthropic repos.

What the re-crawl found:

- **5 newly indexed repos** (53 skills): `caveman-ai/caveman-code`, `dekitproject/ux-ui-promax-skill`, `gongnyang/reelforge`, `superpilot69/vida-open-archive`, `zytedata/claude-skills`. All are catalogued, and qualifying ones are vendored.
- **69 official repos** had new commits. Their skill files changed in 22 places: 1 new skill (`google-gemini/demolab` deep-research) and 21 edited skills. The 15 edited skills that are vendored here were refreshed to the new upstream commit.
- **0 new plugin marketplaces.**
- Re-ranking against the refreshed popularity lists added 132 more distinct skills, including the UK-law variants of the `claude-for-legal` plugins, Shopify agent skills, Zyte, and Chinese, Japanese and Korean translations. 428 candidates were rejected as near-duplicates of skills already present.
