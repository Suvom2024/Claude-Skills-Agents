---
name: skill-catalog-search
description: Search this repo's catalog of every publicly listed Agent Skill (indexed from skills.sh, the Anthropic plugin marketplaces, SkillsMP, Claude plugin hubs and awesome-lists) and install a missing one on demand. Use when the user asks "is there a skill for X", wants a capability that no loaded skill covers, or asks for a Claude Code plugin/marketplace for a tool.
---

# Skill Catalog Search

This repository vendors the most-used and official skills directly into `.claude/skills/`. The **long tail** is
indexed, not vendored, in `catalog/`, so any public skill can be found and installed in seconds.

## Files

| File | What it holds |
|------|---------------|
| `catalog/skills/<a-z, 0-9>.tsv` | Every unique skill: `name, repo, path, description, vendored_as` (sharded by the repo owner's first character) |
| `catalog/plugins.tsv` | Every plugin listed in every `.claude-plugin/marketplace.json` found |
| `catalog/marketplaces.tsv` | Every Claude Code plugin marketplace repo found, with plugin counts |
| `catalog/sources.tsv` | Every source repo scanned, its last commit date, and skill/agent/command counts |
| `catalog/quarantined.tsv` | Skills deliberately **not** vendored because they matched malware or prompt-injection patterns |

## Workflow

1. **Check loaded skills first.** If a skill in `.claude/skills/` already fits, use it.
2. **Search the catalog.** Matching is case-insensitive, and each extra word narrows the results:
   ```bash
   tools/install-skill.sh search <word> [more words...]
   # or directly
   grep -ih "terraform" catalog/skills/*.tsv | grep -i drift | head -50
   ```
   A non-empty `vendored_as` column means the skill is already in `.claude/skills/<that name>`.
3. **Prefer** official vendor repos (e.g. `anthropics/*`, `vercel-labs/*`, `cloudflare/*`, `microsoft/*`,
   `google/*`, `nvidia/*`, `stripe/*`, `supabase/*`) and widely adopted skills over random forks.
4. **Install** after telling the user what you will install and from where:
   ```bash
   tools/install-skill.sh <owner/repo> <path> [target-name]
   ```
   The script sparse-clones only that folder, prints the top of `SKILL.md`, and warns on `curl | sh`,
   base64-decode, or reverse-shell patterns. Read any bundled scripts before running them.
5. **Plugins:** find one in `catalog/plugins.tsv`, then in Claude Code run
   `/plugin marketplace add <marketplace_repo>` followed by `/plugin install <plugin>@<marketplace_name>`.

## Safety

- Never install anything listed in `catalog/quarantined.tsv`.
- Third-party skills run with your permissions. Do not run their scripts blindly. Ask before running anything that
  downloads and executes code, touches credentials, or sends data to unknown hosts.
