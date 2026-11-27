#!/usr/bin/env python3
"""Select Tier-1 skills/agents/commands to vendor, dedupe against the repo, assign names.

Writes plan.jsonl: {kind, repo, key, path, dir, name, target, tier, reason}
and dupes.jsonl / stats.
"""
import os, re, json, glob, hashlib, collections

S = os.environ['SKILLS_WORKDIR']  # scratch dir with clones/, trees/, catalog.d/, sitemaps
REPO = os.path.join(os.environ.get('REPO_ROOT', '.'), '.claude')
FM = re.compile(r'^﻿?---\s*\n(.*?)\n---', re.S)


def key2repo(k):
    if k.startswith('gitlab.osti.gov_'):
        return 'gitlab.osti.gov/genesis/' + k.split('_', 1)[1]
    o, r = k.split('_', 1)
    return f'{o}/{r}'


def slug(s):
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    return s[:80] or 'skill'


def nh(t):
    return hashlib.sha1(re.sub(r'\s+', '', t).encode('utf-8', 'ignore')).hexdigest()


def words(t):
    t = FM.sub('', t, count=1)
    return set(re.findall(r'[a-z0-9]{3,}', t.lower()))


def jacc(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


# ---------- existing repo content ----------
ex_skill_names, ex_hash = {}, set()
for d in os.listdir(os.path.join(REPO, 'skills')):
    p = os.path.join(REPO, 'skills', d)
    if not os.path.isdir(p):
        continue
    sk = None
    for dp, dn, fn in os.walk(p):
        if 'SKILL.md' in fn:
            sk = os.path.join(dp, 'SKILL.md')
            break
    if sk:
        t = open(sk, errors='ignore').read()
        ex_hash.add(nh(t))
        ex_skill_names[d.lower()] = sk
    else:
        ex_skill_names[d.lower()] = None
ex_agent = {}
for kind in ('agents', 'commands'):
    for f in glob.glob(os.path.join(REPO, kind, '**', '*.md'), recursive=True):
        rel = os.path.relpath(f, os.path.join(REPO, kind))
        ex_agent[(kind, rel.lower())] = f
        try:
            ex_hash.add(nh(open(f, errors='ignore').read()))
        except Exception:
            pass

# ---------- tier signals ----------
official_owners = set()
for ln in open(os.path.join(S, 'official_repos.txt')):
    ln = ln.strip().lower()
    if '/' in ln:
        official_owners.add(ln.split('/')[0])
official_owners |= {'anthropics', 'google-deepmind', 'google', 'openai', 'nvidia', 'microsoft', 'gitlab.osti.gov',
                    'github', 'aws', 'awslabs', 'googleworkspace', 'google-gemini', 'forcedotcom', 'dotnet', 'trailofbits'}

ss_rank = {}
i = 0
for f in ('sitemap-skills-1.xml', 'sitemap-skills-2.xml'):
    for m in re.finditer(r'<loc>https://www\.skills\.sh/([^/<]+)/([^/<]+)/([^<]+)</loc>', open(os.path.join(S, f)).read()):
        i += 1
        ss_rank.setdefault((f'{m.group(1)}/{m.group(2)}'.lower(), m.group(3).lower()), i)
popular = set()
for f in glob.glob(os.path.join(S, 'sm', 'skillsmp.com_sitemaps_skills-popular.xml')):
    for m in re.finditer(r'creators/([^/<]+)/([^/<]+)/([^<]+)</loc>', open(f).read()):
        popular.add((f'{m.group(1)}/{m.group(2)}'.lower(), m.group(3).lower()))
for f in glob.glob(os.path.join(S, 'sm', 'claudemarketplaces.com_sitemaps_skills-0.xml')):
    for m in re.finditer(r'/skills/([^/<]+)/([^/<]+)/([^<]+)</loc>', open(f).read()):
        popular.add((f'{m.group(1)}/{m.group(2)}'.lower(), m.group(3).lower()))

mkt = collections.defaultdict(list)  # repo -> [(marketplace, subpath)]
for p in json.load(open(os.path.join(S, 'anthropic_mkt_plugins.json'))):
    if p['repo']:
        mkt[p['repo'].lower()].append((p['marketplace'], (p['subpath'] or '').strip('/')))

ss_repos = {r for (r, _) in ss_rank}

SEVERE = {'base64-to-shell', 'paste-site-payload', 'reverse-shell', 'password-protected-archive',
          'credential-harvest', 'clawhavoc-indicator', 'gatekeeper-bypass', 'hide-from-user'}


def tier_of(rec, repo):
    owner = repo.split('/')[0]
    nm = rec['name'].lower()
    base = os.path.basename(rec['dir']).lower() if rec['dir'] else nm
    if owner == 'anthropics' or repo == 'gitlab.osti.gov/genesis/genesis-skills':
        return 0, 'anthropic-or-gov-official'
    if owner in official_owners:
        return 1, 'official-vendor'
    for mk, sub in mkt.get(repo, []):
        if not sub or rec['path'].startswith(sub + '/'):
            return (2 if mk == 'claude-plugins-official' else 4), mk
    r = ss_rank.get((repo, nm)) or ss_rank.get((repo, base)) or ss_rank.get((repo, slug(nm)))
    if r:
        return 3 + r / 100000.0, 'skills.sh-top20k'
    dslug = rec['dir'].lower().replace('/', '-')
    if (repo, base) in popular or (repo, dslug) in popular or (repo, nm) in popular:
        return 5, 'registry-popular'
    return None, None


recs = []
for f in glob.glob(os.path.join(S, 'catalog.d', '*.jsonl')):
    for ln in open(f):
        recs.append(json.loads(ln))
print('catalog records', len(recs))

cands = []
for r in recs:
    repo = key2repo(r['repo'])
    r['repo_full'] = repo.lower()
    if r['kind'] == 'skill':
        t, why = tier_of(r, repo.lower())
    else:
        # plugin agents / commands: only from official owners or Anthropic-marketplace plugin repos
        owner = repo.lower().split('/')[0]
        if owner in official_owners:
            t, why = (0 if owner == 'anthropics' else 1), 'official-vendor'
        elif repo.lower() in mkt:
            t, why = 2, 'anthropic-marketplace-plugin'
        else:
            t, why = None, None
    if t is None:
        continue
    r['tier'], r['reason'] = t, why
    cands.append(r)
cands.sort(key=lambda r: (r['tier'], r['repo'], r['path']))
print('tier candidates', collections.Counter(r['kind'] for r in cands))

seen_hash = set(ex_hash)
taken = set(ex_skill_names)                 # skill target names
taken_ac = {(k, rel) for (k, rel) in ex_agent}  # agents/commands rel paths
by_name_words = collections.defaultdict(list)
plan, dupes = [], collections.Counter()
quarantine = []


def words_of_path(p):
    try:
        return words(open(p, errors='ignore').read())
    except Exception:
        return set()


for r in cands:
    if r['hash'] in seen_hash:
        dupes['exact'] += 1
        continue
    if set(r['flags']) & SEVERE:
        quarantine.append(r)
        continue
    src = os.path.join(S, 'clones', r['repo'], r['path'])
    owner, rname = r['repo_full'].split('/')[-2:] if r['repo_full'].count('/') >= 1 else ('x', 'x')
    if r['kind'] == 'skill':
        base = slug(r['name'] or os.path.basename(r['dir']))
        w = None
        # near-duplicate check against same-named skills (existing + already planned)
        sims = []
        if base in ex_skill_names and ex_skill_names[base]:
            sims.append(ex_skill_names[base])
        sims += by_name_words.get(base, [])
        if sims:
            w = words_of_path(src)
            if any(jacc(w, words_of_path(p)) >= 0.75 for p in sims[:25]):
                dupes['near'] += 1
                seen_hash.add(r['hash'])
                continue
        target = base
        segs = r['dir'].split('/')
        plug = ''
        if 'skills' in segs[:-1]:
            i = len(segs) - 1 - segs[::-1].index('skills', 1) if 'skills' in segs[:-1] else -1
            plug = segs[i - 1] if i > 0 else ''
        if plug.lower() in ('', '.claude', '.agents', '.github', 'src', 'plugins', '.codex', '.cursor'):
            plug = ''
        opts = [base, slug(f'{owner}-{base}')]
        if plug:
            opts += [slug(f'{plug}-{base}'), slug(f'{owner}-{plug}-{base}')]
        opts += [slug(f'{owner}-{rname}-{base}')]
        if plug:
            opts += [slug(f'{owner}-{rname}-{plug}-{base}')]
        for cand in opts:
            if cand not in taken:
                target = cand
                break
        else:
            n = 2
            while f'{base}-{n}' in taken:
                n += 1
            target = f'{base}-{n}'
        taken.add(target)
        by_name_words[base].append(src)
    else:
        kind = 'agents' if r['kind'] == 'agent' else 'commands'
        try:
            txt = open(src, errors='ignore').read()
        except Exception:
            continue
        if 'CLAUDE_PLUGIN_ROOT' in txt:
            dupes['plugin-root-dependent'] += 1
            continue
        fname = slug(os.path.basename(r['path'])[:-3]) + '.md'
        target = fname
        segs = r['path'].split('/')
        kd = 'agents' if r['kind'] == 'agent' else 'commands'
        plug = ''
        if kd in segs:
            i = segs.index(kd)
            plug = segs[i - 1] if i > 0 else ''
        if plug.lower() in ('.claude', '.agents', '.github', 'src', 'plugins', '.codex', '.cursor', '.opencode'):
            plug = ''
        stem = fname[:-3]
        opts = [fname, slug(f'{owner}-{stem}') + '.md']
        if plug:
            opts += [slug(f'{plug}-{stem}') + '.md', slug(f'{owner}-{plug}-{stem}') + '.md']
        opts += [slug(f'{owner}-{rname}-{stem}') + '.md']
        if plug:
            opts += [slug(f'{owner}-{rname}-{plug}-{stem}') + '.md']
        for cand in opts:
            if (kind, cand) not in taken_ac:
                target = cand
                break
        else:
            dupes['name-exhausted'] += 1
            continue
        taken_ac.add((kind, target))
    seen_hash.add(r['hash'])
    plan.append(dict(kind=r['kind'], key=r['repo'], repo=r['repo_full'], path=r['path'], dir=r['dir'],
                     name=r['name'], description=r['description'], target=target, tier=r['tier'], reason=r['reason']))

with open(os.path.join(S, 'plan.jsonl'), 'w') as f:
    for p in plan:
        f.write(json.dumps(p, ensure_ascii=False) + '\n')
with open(os.path.join(S, 'quarantine.jsonl'), 'w') as f:
    for q in quarantine:
        f.write(json.dumps(dict(repo=q['repo_full'], path=q['path'], name=q['name'], flags=q['flags']), ensure_ascii=False) + '\n')
print('plan', collections.Counter(p['kind'] for p in plan))
print('by reason', collections.Counter((p['kind'], p['reason']) for p in plan))
print('dupes', dupes, 'quarantine', len(quarantine))
