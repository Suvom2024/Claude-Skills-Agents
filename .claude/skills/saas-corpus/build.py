"""
Build a self-contained index.html browser for the SaaS Founder Corpus.

Usage: python3 build.py

Reads every .md under notes/, companies/, functions/, stages/, frameworks/,
benchmarks/, failures/ and emits a single index.html with all content inline.
Open the output file by double-clicking it; no server required.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
DIRS = ["companies", "functions", "stages", "frameworks", "benchmarks", "failures", "notes"]

# Section labels / ordering
SECTION_LABELS = {
    "companies": "Company Case Studies",
    "functions": "Function Guides",
    "stages": "Stage Playbooks",
    "frameworks": "Frameworks",
    "benchmarks": "Benchmarks",
    "failures": "Failures / Post-Mortems",
    "notes": "Atomic Notes",
}

def parse_frontmatter(text):
    """Return (frontmatter_dict, body) — minimal YAML-ish parser for simple key: value pairs."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    fm_text = text[4:end]
    body = text[end + 5:]
    fm = {}
    current_key = None
    for line in fm_text.split("\n"):
        if not line.strip():
            continue
        m = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if m:
            current_key = m.group(1)
            val = m.group(2).strip()
            fm[current_key] = val
        else:
            # Continuation (e.g., list item under a key)
            if current_key:
                fm[current_key] = fm.get(current_key, "") + "\n" + line.strip()
    return fm, body

def slug_from_path(path):
    return path.stem  # basename without extension

def collect_files():
    """Return dict: {section: [(slug, title, rel_path, content), ...]}"""
    out = {s: [] for s in DIRS}
    for section in DIRS:
        section_dir = ROOT / section
        if not section_dir.exists():
            continue
        for md in sorted(section_dir.glob("*.md")):
            text = md.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(text)
            slug = slug_from_path(md)
            title = fm.get("title", slug).strip('"').strip("'")
            # Collapse internal newlines in title
            title = title.replace("\n", " ").strip()
            out[section].append({
                "slug": slug,
                "title": title,
                "path": f"{section}/{md.name}",
                "content": text,
                "companies": fm.get("companies", ""),
                "functions": fm.get("functions", ""),
                "tags": fm.get("tags", ""),
            })
    return out

def make_nav_tree(files_by_section):
    """Group atomic notes by company for easier navigation."""
    company_groups = {}
    other_notes = []
    for note in files_by_section.get("notes", []):
        cos = note.get("companies", "")
        m = re.findall(r"[a-zA-Z0-9_-]+", cos)
        if m:
            primary = m[0]
            company_groups.setdefault(primary, []).append(note)
        else:
            other_notes.append(note)
    return company_groups, other_notes

def render_html(files_by_section):
    company_groups, other_notes = make_nav_tree(files_by_section)

    # Build a searchable JSON index of all files (slug -> content)
    all_items = []
    for section in DIRS:
        for item in files_by_section.get(section, []):
            all_items.append({
                "slug": item["slug"],
                "title": item["title"],
                "section": section,
                "path": item["path"],
                "companies": item["companies"],
                "functions": item["functions"],
                "tags": item["tags"],
            })
    index_json = json.dumps(all_items, ensure_ascii=False)

    # Build nav HTML
    nav_html = []

    # Top-level sections (non-atomic-notes)
    for section in ["companies", "functions", "stages", "frameworks", "benchmarks", "failures"]:
        items = files_by_section.get(section, [])
        if not items:
            continue
        nav_html.append(f'<div class="nav-section"><h3>{SECTION_LABELS[section]}</h3><ul>')
        for item in items:
            nav_html.append(f'<li><a href="#{item["slug"]}" data-slug="{item["slug"]}">{item["title"]}</a></li>')
        nav_html.append("</ul></div>")

    # Atomic notes grouped by company
    nav_html.append('<div class="nav-section"><h3>Atomic Notes</h3>')
    for company, notes in sorted(company_groups.items()):
        nav_html.append(f'<details open><summary>{company.title()} ({len(notes)})</summary><ul>')
        for note in sorted(notes, key=lambda x: x["slug"]):
            nav_html.append(f'<li><a href="#{note["slug"]}" data-slug="{note["slug"]}">{note["title"]}</a></li>')
        nav_html.append("</ul></details>")
    if other_notes:
        nav_html.append('<details><summary>Other</summary><ul>')
        for note in sorted(other_notes, key=lambda x: x["slug"]):
            nav_html.append(f'<li><a href="#{note["slug"]}" data-slug="{note["slug"]}">{note["title"]}</a></li>')
        nav_html.append("</ul></details>")
    nav_html.append("</div>")

    nav_html_str = "\n".join(nav_html)

    # Build content pane — all documents as hidden script tags
    content_blocks = []
    for section in DIRS:
        for item in files_by_section.get(section, []):
            # Use script with type that the browser won't execute.
            # Escape </script> in content by splitting the tag across strings.
            safe_content = item["content"].replace("</script>", "<\\/script>")
            content_blocks.append(
                f'<script type="text/plain" id="doc-{item["slug"]}" data-section="{section}" data-title="{item["title"].replace(chr(34), "&quot;")}">{safe_content}</script>'
            )
    content_blocks_str = "\n".join(content_blocks)

    html = HTML_TEMPLATE.format(
        nav=nav_html_str,
        content_blocks=content_blocks_str,
        index_json=index_json,
        total_count=len(all_items),
        company_count=len(files_by_section.get("companies", [])),
        note_count=len(files_by_section.get("notes", [])),
        function_count=len(files_by_section.get("functions", [])),
        stage_count=len(files_by_section.get("stages", [])),
    )
    return html

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The B2B SaaS Founder Corpus</title>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<style>
  :root {{
    --bg: #0f1115;
    --panel: #161a22;
    --panel-2: #1c2230;
    --border: #2a3040;
    --text: #e6e8eb;
    --muted: #8a93a6;
    --accent: #7cb7ff;
    --accent-2: #ffc864;
    --link: #9ecbff;
    --quote: #262d3d;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; height: 100%; }}
  body {{
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', system-ui, sans-serif;
    display: grid;
    grid-template-columns: 320px 1fr;
    grid-template-rows: auto 1fr;
    grid-template-areas:
      "header header"
      "nav main";
    height: 100vh;
  }}
  header {{
    grid-area: header;
    padding: 14px 24px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  header h1 {{
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 0.2px;
  }}
  header .stats {{
    color: var(--muted);
    font-size: 12px;
  }}
  header .search-wrap {{
    flex: 1;
    display: flex;
    gap: 8px;
    max-width: 520px;
    margin-left: auto;
  }}
  header input[type="text"] {{
    flex: 1;
    background: var(--panel-2);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 13px;
  }}
  header input[type="text"]:focus {{
    outline: none;
    border-color: var(--accent);
  }}
  nav {{
    grid-area: nav;
    background: var(--panel);
    border-right: 1px solid var(--border);
    overflow-y: auto;
    padding: 16px 14px 32px;
    font-size: 13px;
  }}
  nav .nav-section {{
    margin-bottom: 18px;
  }}
  nav h3 {{
    font-size: 11px;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: var(--muted);
    margin: 0 0 8px 0;
    padding: 0 4px;
  }}
  nav ul {{ list-style: none; padding: 0; margin: 0; }}
  nav li {{ margin: 0; padding: 0; }}
  nav a {{
    display: block;
    padding: 5px 8px;
    color: var(--text);
    text-decoration: none;
    border-radius: 4px;
    font-size: 12.5px;
    line-height: 1.4;
    transition: background 0.12s;
  }}
  nav a:hover {{
    background: var(--panel-2);
  }}
  nav a.active {{
    background: var(--quote);
    color: var(--accent);
  }}
  nav details {{
    margin-bottom: 4px;
  }}
  nav details summary {{
    cursor: pointer;
    padding: 4px 4px;
    color: var(--accent-2);
    font-weight: 500;
    font-size: 12.5px;
    list-style: none;
  }}
  nav details summary::-webkit-details-marker {{ display: none; }}
  nav details summary::before {{
    content: "▸ ";
    display: inline-block;
    transition: transform 0.1s;
  }}
  nav details[open] summary::before {{
    content: "▾ ";
  }}
  main {{
    grid-area: main;
    overflow-y: auto;
    padding: 24px 40px 80px;
  }}
  #content {{
    max-width: 800px;
    margin: 0 auto;
    line-height: 1.65;
    font-size: 15px;
  }}
  #content h1 {{ font-size: 26px; margin: 0 0 16px; line-height: 1.3; color: var(--text); }}
  #content h2 {{ font-size: 19px; margin: 28px 0 10px; color: var(--accent-2); border-bottom: 1px solid var(--border); padding-bottom: 6px; }}
  #content h3 {{ font-size: 16px; margin: 22px 0 8px; color: var(--accent); }}
  #content p {{ margin: 10px 0; }}
  #content a {{ color: var(--link); text-decoration: none; border-bottom: 1px dotted var(--link); }}
  #content a:hover {{ border-bottom-style: solid; }}
  #content code {{
    background: var(--panel-2);
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 13px;
    font-family: ui-monospace, 'SF Mono', 'Menlo', monospace;
  }}
  #content pre {{
    background: var(--panel-2);
    padding: 14px 16px;
    border-radius: 6px;
    overflow-x: auto;
    border: 1px solid var(--border);
  }}
  #content pre code {{ background: transparent; padding: 0; }}
  #content blockquote {{
    border-left: 3px solid var(--accent);
    background: var(--quote);
    padding: 10px 16px;
    margin: 14px 0;
    border-radius: 0 4px 4px 0;
    color: var(--muted);
  }}
  #content table {{
    border-collapse: collapse;
    margin: 14px 0;
    width: 100%;
    font-size: 13.5px;
  }}
  #content th, #content td {{
    border: 1px solid var(--border);
    padding: 8px 12px;
    text-align: left;
  }}
  #content th {{ background: var(--panel-2); color: var(--accent-2); }}
  #content ul, #content ol {{ padding-left: 24px; }}
  #content li {{ margin: 5px 0; }}
  #content hr {{ border: 0; border-top: 1px solid var(--border); margin: 24px 0; }}
  .breadcrumb {{
    font-size: 12px;
    color: var(--muted);
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 1px;
  }}
  .welcome {{
    padding: 20px 0;
  }}
  .welcome .card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 18px 22px;
    margin: 12px 0;
  }}
  .welcome h1 {{ margin-top: 0; }}
  .wikilink {{
    color: var(--accent-2);
    cursor: pointer;
    border-bottom: 1px dotted var(--accent-2);
  }}
  .wikilink:hover {{ border-bottom-style: solid; }}
  .wikilink.broken {{ color: #ff9e9e; border-color: #ff9e9e; }}
  .search-results {{
    margin: 20px 0;
  }}
  .search-result {{
    padding: 14px 16px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 6px;
    margin-bottom: 10px;
    cursor: pointer;
    transition: border-color 0.15s;
  }}
  .search-result:hover {{
    border-color: var(--accent);
  }}
  .search-result .title {{
    font-weight: 600;
    margin-bottom: 4px;
    color: var(--accent);
  }}
  .search-result .meta {{
    font-size: 11px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
  }}
  .search-result .excerpt {{
    margin-top: 8px;
    font-size: 13px;
    color: var(--muted);
  }}
  mark {{ background: var(--accent-2); color: #000; padding: 0 2px; border-radius: 2px; }}
  .empty-msg {{
    color: var(--muted);
    font-style: italic;
    padding: 30px;
    text-align: center;
  }}
</style>
</head>
<body>

<header>
  <h1>B2B SaaS Founder Corpus</h1>
  <span class="stats">{total_count} entries — {company_count} companies · {note_count} atomic notes · {function_count} function guides · {stage_count} stage playbooks</span>
  <div class="search-wrap">
    <input type="text" id="search" placeholder="Search across notes (e.g., 'pricing Figma', 'category creation', 'PLG benchmarks')..." autocomplete="off">
  </div>
</header>

<nav id="nav">
{nav}
</nav>

<main>
  <article id="content">
    <div class="welcome">
      <h1>The B2B SaaS Founder Corpus</h1>
      <p>A curated, citation-backed knowledge base of how actual B2B SaaS companies were built — what worked, what didn't, and why. Every note has verbatim quotes, dated numbers, named counterexamples, and explicit "when does / when does NOT apply" sections.</p>

      <div class="card">
        <h3 style="margin-top:0">How to use this</h3>
        <ul>
          <li><strong>Browse via the left sidebar</strong> — company case studies, function guides, and atomic notes grouped by company.</li>
          <li><strong>Search</strong> with the bar at top — full-text across every note, case study, and guide.</li>
          <li><strong>Click <span class="wikilink">[[blue-dashed links]]</span></strong> in any note to navigate to related notes.</li>
        </ul>
      </div>

      <div class="card">
        <h3 style="margin-top:0">Recommended starting points</h3>
        <ul>
          <li><a href="#figma" class="wikilink" data-slug="figma">Figma case study</a> — the canonical PLG B2B SaaS arc (2012 → 2025 IPO).</li>
          <li><a href="#ramp" class="wikilink" data-slug="ramp">Ramp case study</a> — compound-startup thesis, velocity as product, $7.6B → $32B in 20 months.</li>
          <li><a href="#linear" class="wikilink" data-slug="linear">Linear case study</a> — quality-as-moat, $1.25B valuation on $35K marketing spend.</li>
          <li><a href="#gong" class="wikilink" data-slug="gong">Gong case study</a> — category creation (Revenue Intelligence), data-as-marketing, valuation markdown.</li>
          <li><a href="#notion" class="wikilink" data-slug="notion">Notion case study</a> — 2015 Kyoto rebuild, community-led growth, "growing into" a 2021 valuation.</li>
          <li><a href="#gtm-plg" class="wikilink" data-slug="gtm-plg">GTM — Product-Led Growth</a> — the cross-company reading path.</li>
        </ul>
      </div>
    </div>
  </article>
</main>

{content_blocks}

<script>
  const INDEX = {index_json};
  const indexBySlug = Object.fromEntries(INDEX.map(x => [x.slug, x]));

  marked.setOptions({{ breaks: false, gfm: true }});

  function renderMarkdown(md) {{
    // Pre-process Obsidian-style [[wikilinks]]
    const processed = md.replace(/\[\[([^\]]+?)\]\]/g, (_, target) => {{
      const slug = target.trim();
      const hit = indexBySlug[slug];
      const cls = hit ? 'wikilink' : 'wikilink broken';
      const title = hit ? hit.title.replace(/"/g, '&quot;') : `missing: ${{slug}}`;
      return `<span class="${{cls}}" data-slug="${{slug}}" title="${{title}}">${{hit ? hit.title : slug}}</span>`;
    }});
    return marked.parse(processed);
  }}

  function getDocText(slug) {{
    const el = document.getElementById('doc-' + slug);
    return el ? el.textContent : null;
  }}

  function showDoc(slug) {{
    const el = document.getElementById('doc-' + slug);
    if (!el) {{
      document.getElementById('content').innerHTML = '<div class="empty-msg">Not found: ' + slug + '</div>';
      return;
    }}
    const md = el.textContent;
    // Strip leading YAML frontmatter for display
    const stripped = md.replace(/^---\n[\s\S]*?\n---\n/, '');
    const section = el.getAttribute('data-section');
    const sectionLabels = {{
      companies: 'Company case study',
      functions: 'Function guide',
      stages: 'Stage playbook',
      frameworks: 'Framework',
      benchmarks: 'Benchmark',
      failures: 'Failure / post-mortem',
      notes: 'Atomic note'
    }};
    const html = `<div class="breadcrumb">${{sectionLabels[section] || section}}</div>` + renderMarkdown(stripped);
    document.getElementById('content').innerHTML = html;
    document.querySelectorAll('nav a').forEach(a => a.classList.toggle('active', a.dataset.slug === slug));
    window.scrollTo({{ top: 0 }});
    document.querySelector('main').scrollTo({{ top: 0 }});
    if (location.hash !== '#' + slug) {{
      history.replaceState(null, '', '#' + slug);
    }}
  }}

  // Delegate clicks for nav + wikilinks
  document.addEventListener('click', e => {{
    const target = e.target.closest('[data-slug]');
    if (target) {{
      e.preventDefault();
      showDoc(target.dataset.slug);
    }}
  }});

  // Hash navigation
  window.addEventListener('hashchange', () => {{
    const slug = location.hash.replace(/^#/, '');
    if (slug) showDoc(slug);
  }});

  // Initial load from hash
  if (location.hash) {{
    const slug = location.hash.replace(/^#/, '');
    if (indexBySlug[slug]) showDoc(slug);
  }}

  // Search
  const searchInput = document.getElementById('search');
  let searchTimer;
  searchInput.addEventListener('input', () => {{
    clearTimeout(searchTimer);
    searchTimer = setTimeout(runSearch, 120);
  }});

  function runSearch() {{
    const q = searchInput.value.trim().toLowerCase();
    if (!q) {{
      // Restore whatever was showing (or welcome)
      const slug = location.hash.replace(/^#/, '');
      if (slug && indexBySlug[slug]) showDoc(slug);
      return;
    }}
    const terms = q.split(/\s+/);
    const results = [];
    for (const item of INDEX) {{
      const text = getDocText(item.slug) || '';
      const haystack = (item.title + ' ' + text + ' ' + item.tags + ' ' + item.companies + ' ' + item.functions).toLowerCase();
      let score = 0;
      let allMatch = true;
      for (const t of terms) {{
        const hits = haystack.split(t).length - 1;
        if (hits === 0) {{ allMatch = false; break; }}
        score += hits;
        if (item.title.toLowerCase().includes(t)) score += 10;
      }}
      if (allMatch) {{
        // Build an excerpt around the first match in the body
        const bodyLower = text.toLowerCase();
        const firstHit = bodyLower.indexOf(terms[0]);
        let excerpt = '';
        if (firstHit !== -1) {{
          const start = Math.max(0, firstHit - 80);
          const end = Math.min(text.length, firstHit + 160);
          excerpt = (start > 0 ? '…' : '') + text.slice(start, end).replace(/\s+/g, ' ') + (end < text.length ? '…' : '');
          for (const t of terms) {{
            const re = new RegExp('(' + t.replace(/[.*+?^${{}}()|[\]\\]/g, '\\$&') + ')', 'gi');
            excerpt = excerpt.replace(re, '<mark>$1</mark>');
          }}
        }}
        results.push({{ item, score, excerpt }});
      }}
    }}
    results.sort((a, b) => b.score - a.score);
    const sectionLabels = {{
      companies: 'Company', functions: 'Function', stages: 'Stage', frameworks: 'Framework',
      benchmarks: 'Benchmark', failures: 'Failure', notes: 'Note'
    }};
    const html = results.length
      ? '<h1>Search results</h1><div class="breadcrumb">' + results.length + ' match' + (results.length === 1 ? '' : 'es') + ' for "' + q + '"</div><div class="search-results">' +
        results.map(r =>
          `<div class="search-result" data-slug="${{r.item.slug}}">
             <div class="meta">${{sectionLabels[r.item.section] || r.item.section}}</div>
             <div class="title">${{r.item.title}}</div>
             ${{r.excerpt ? `<div class="excerpt">${{r.excerpt}}</div>` : ''}}
           </div>`
        ).join('') + '</div>'
      : '<h1>Search results</h1><div class="empty-msg">No matches for "' + q + '".</div>';
    document.getElementById('content').innerHTML = html;
  }}
</script>

</body>
</html>
"""

def main():
    files = collect_files()
    html = render_html(files)
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    total = sum(len(v) for v in files.values())
    print(f"Built {out} with {total} entries across {len([s for s in DIRS if files[s]])} sections.")

if __name__ == "__main__":
    main()
