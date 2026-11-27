# Claude Code Skills & Agents: Complete Collection

**52,016 Skills | 5,012 Agents | 4,956 Commands**, plus a searchable catalog of **590,966 unique public skills**
and **66,737 plugins** across **11,010 Claude Code plugin marketplaces**. Snapshot: 2026-11-27.

Sources:

- Anthropic: `anthropics/skills`, `claude-plugins-official`, `claude-plugins-community`, `knowledge-work-plugins`, `claude-for-legal`, `financial-services`, `life-sciences`, `healthcare` and more.
- Official vendor skill repos: Vercel, Cloudflare, Microsoft, Google, Google DeepMind, NVIDIA, OpenAI, AWS, Stripe, Supabase, Sentry, Datadog, HashiCorp, Hugging Face, Expo, Figma, Notion, Trail of Bits, Pulumi, DOE Genesis and many more.
- Everything in the skills.sh top 20,000 and the popular lists of other registries.

## What's inside

| Path | Contents |
|------|----------|
| `.claude/skills/` | Vendored skills: official, Anthropic-marketplace and widely used ones, deduplicated |
| `.claude/agents/`, `.claude/commands/` | Subagents and slash commands, including the standalone ones from Anthropic-marketplace plugins |
| `catalog/` | Index of **every** public skill, plugin and marketplace found, with sources, coverage and a security quarantine list. See [`catalog/README.md`](catalog/README.md) |
| `tools/install-skill.sh` | Search the catalog and install any long-tail skill on demand |
| `tools/refresh-pipeline/` | Scripts that rebuild the catalog |

## Install

```bash
cd /your/project
git clone https://github.com/Suvom2024/Claude-Skills-Agents.git .claude-temp
cp -r .claude-temp/.claude .
rm -rf .claude-temp
```

Open Claude Code and everything auto-activates.

> Tip: tens of thousands of skills is far more than any single project needs. Claude Code only lists as many
> skill descriptions as fit its budget. For best results copy just the folders you want, or keep the full set and
> let `skill-catalog-search` find the rest:
> ```bash
> cp -r .claude-temp/.claude/skills/{pdf,docx,xlsx,pptx,skill-catalog-search} .claude/skills/
> ```

## Find and install anything else

```bash
tools/install-skill.sh search kubernetes helm          # search all ~591k indexed skills
tools/install-skill.sh anthropics/skills skills/pdf    # install one folder via sparse clone
```

Plugins: look one up in `catalog/plugins.tsv`, then run `/plugin marketplace add <repo>` and
`/plugin install <plugin>@<marketplace>`.

## Safety

Every vendored file was screened for:

- `curl | sh` from unknown hosts
- base64-to-shell
- reverse shells
- paste-site payloads
- password-protected archives
- credential harvesting
- hidden-instruction and prompt-injection patterns

1,806 skills that matched these patterns are listed in `catalog/quarantined.tsv` and were **not** vendored.
Heuristics are not a guarantee: review third-party scripts before running them.
