# Catalog refresh pipeline

These are the scripts that produced `catalog/` and the vendored skills in the 2026-11-27 update.

1. Collect the candidate repo list (`owner/repo` per line) from:
   - skills.sh `sitemap-owners.xml` and `sitemap-skills-*.xml`
   - `anthropics/claude-plugins-{official,community}` marketplace files
   - SkillsMP and claudemarketplaces sitemaps
   - claudepluginhub marketplace slugs, resolved with `resolve.sh`
   - awesome-lists
2. Scan each repo: `xargs -P 32 -n1 ./scan2.sh`. This takes a tree-only blobless clone and keeps the repo only if it has skills, agents, commands or plugins.
3. Fetch the content: `./fetchmd.sh <key>`. This sparse-checks-out only `SKILL.md`, `agents/*.md`, `commands/**/*.md` and `.claude-plugin/*.json`.
4. Build the catalog: `python3 catalog.py`. It writes one `catalog.d/<repo>.jsonl` per repo with name, description, content hash and security flags.
5. Select what to vendor: `python3 select.py` → `plan.jsonl`. This ranks by tier, then dedupes exact and near-duplicate content and assigns names.
6. Vendor: `python3 vendor.py 12`. This sparse-checks-out each planned skill folder, filters file types and sizes, security-scans, and copies the result into `.claude/`.
7. Render: `python3 render.py` → `catalog/*.tsv`.

Required environment variables:

- `SKILLS_WORKDIR`: scratch dir; needs about 60 GB.
- `REPO_ROOT`: this repo.
- `BASELINE_REPO`: a pristine checkout used for dedupe.

`select.py` also expects these inputs in `$SKILLS_WORKDIR`:

- `official_repos.txt`
- `anthropic_mkt_plugins.json`
- `sitemap-skills-*.xml`
- `sm/*` sitemaps
