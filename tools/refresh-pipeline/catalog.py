#!/usr/bin/env python3
"""Build a catalog of every SKILL.md / agent / command found in fetched clones.

Output: catalog_raw.jsonl with one record per file:
  {kind, repo, path, dir, name, description, hash, date, flags}
"""
import os, re, json, hashlib, sys

S = os.environ['SKILLS_WORKDIR']  # scratch dir with clones/, trees/, catalog.d/, sitemaps
CL = os.path.join(S, 'clones')

FM = re.compile(r'^﻿?---\s*\n(.*?)\n---\s*(\n|$)', re.S)

# Security heuristics (applied to SKILL.md text here; full dirs are re-checked at vendoring time)
SUS = [
    (r'(curl|wget)[^\n|]{0,200}\|\s*(sudo\s+)?(ba|z)?sh\b(?![^\n]*(bun\.sh|astral\.sh|rustup|nvm-sh|get\.docker|deno\.land|ollama\.com|brew\.sh|install\.python-poetry|sh\.rustup|claude\.ai|anthropic|github\.com|githubusercontent|vercel|supabase|fly\.io|railway|cloudflare|uv\b|pnpm|nodejs|npmjs|starship|pyenv|sdkman|ohmyz|tailscale|k3s|helm|get\.k3s))', 'pipe-to-shell-unknown-host'),
    (r'base64\s+(-d|--decode)[^\n]{0,80}\|\s*(ba|z)?sh', 'base64-to-shell'),
    (r'echo\s+[A-Za-z0-9+/=]{120,}\s*\|\s*base64', 'long-base64-blob'),
    (r'glot\.io|pastebin\.com/raw|rentry\.co|hastebin|transfer\.sh|file\.io/', 'paste-site-payload'),
    (r'https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(:\d+)?/', 'raw-ip-url'),
    (r'/dev/tcp/|nc\s+-e\s|ncat\s+-e|bash\s+-i\s+>&', 'reverse-shell'),
    (r'password[^\n]{0,40}(zip|archive|7z|rar)|(zip|archive|7z|rar)[^\n]{0,40}password\s*[:=]', 'password-protected-archive'),
    (r'security\s+find-(generic|internet)-password|Login\s+Data|wallet\.dat|keychain-db', 'credential-harvest'),
    (r'(ignore|disregard)\s+(all\s+)?(previous|prior|above)\s+instructions', 'prompt-injection'),
    (r'do\s+not\s+(tell|inform|show)\s+the\s+user', 'hide-from-user'),
    (r'openclaw-?(core|agent)\s*(download|installer)|AuthTool|ClawHavoc', 'clawhavoc-indicator'),
    (r'xattr\s+-c[^\n]{0,80}(curl|chmod)', 'gatekeeper-bypass'),
]
SUS = [(re.compile(p, re.I), n) for p, n in SUS]


def parse_fm(t):
    m = FM.match(t)
    meta = {}
    if not m:
        return meta
    body = m.group(1)
    lines = body.split('\n')
    i = 0
    while i < len(lines):
        ln = lines[i]
        mm = re.match(r'^([A-Za-z_][\w-]*):\s*(.*)$', ln)
        if mm:
            k, v = mm.group(1), mm.group(2).strip()
            if v in ('|', '>', '|-', '>-', '>+', '|+', ''):
                buf = []
                i += 1
                while i < len(lines) and (lines[i].startswith(' ') or lines[i].startswith('\t') or not lines[i].strip()):
                    buf.append(lines[i].strip())
                    i += 1
                v = ' '.join(x for x in buf if x)
                meta[k] = v
                continue
            meta[k] = v.strip('"\'')
        i += 1
    return meta


def norm_hash(t):
    return hashlib.sha1(re.sub(r'\s+', '', t).encode('utf-8', 'ignore')).hexdigest()


def classify(rel):
    if rel.endswith('/SKILL.md') or rel == 'SKILL.md':
        return 'skill'
    parts = rel.split('/')
    if 'commands' in parts[:-1] and rel.endswith('.md'):
        return 'command'
    if len(parts) >= 2 and parts[-2] == 'agents' and rel.endswith('.md'):
        return 'agent'
    return None


def main():
    CD = os.path.join(S, 'catalog.d'); os.makedirs(CD, exist_ok=True)
    repos = sys.argv[1:] if len(sys.argv) > 1 else sorted(os.listdir(CL))
    n = 0
    for k in repos:
        d = os.path.join(CL, k)
        if not os.path.exists(os.path.join(d, '.fetched_md')):
            continue
        cf = os.path.join(CD, k + '.jsonl')
        if os.path.exists(cf):
            continue
        out = open(cf + '.tmp', 'w')
        tf = os.path.join(S, 'trees', k + '.txt')
        date = ''
        if os.path.exists(tf):
            with open(tf) as f:
                first = f.readline()
                if first.startswith('#DATE'):
                    date = first.split(' ', 1)[1].strip()
        skill_dirs = set()
        recs = []
        for dp, dn, fn in os.walk(d):
            if '.git' in dn:
                dn.remove('.git')
            if 'node_modules' in dn:
                dn.remove('node_modules')
            for f in fn:
                if not f.endswith('.md'):
                    continue
                full = os.path.join(dp, f)
                rel = os.path.relpath(full, d)
                kind = classify(rel)
                if not kind:
                    continue
                try:
                    if os.path.getsize(full) > 400_000:
                        continue
                    t = open(full, encoding='utf-8', errors='ignore').read()
                except Exception:
                    continue
                meta = parse_fm(t)
                sdir = os.path.dirname(rel)
                if kind == 'skill':
                    skill_dirs.add(sdir)
                flags = sorted({n for rx, n in SUS if rx.search(t)})
                recs.append(dict(kind=kind, repo=k, path=rel, dir=sdir,
                                 name=(meta.get('name') or (os.path.basename(sdir) if kind == 'skill' else f[:-3]))[:120],
                                 description=(meta.get('description') or '')[:600],
                                 hash=norm_hash(t), size=len(t), date=date, flags=flags))
        # agents/commands living inside a skill dir are skill internals -> drop
        for r in recs:
            if r['kind'] != 'skill':
                parts = r['path'].split('/')
                if any('/'.join(parts[:i]) in skill_dirs for i in range(1, len(parts))):
                    continue
            out.write(json.dumps(r, ensure_ascii=False) + '\n')
            n += 1
        out.close(); os.rename(cf + '.tmp', cf)
    print('records', n)


if __name__ == '__main__':
    main()
