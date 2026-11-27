#!/usr/bin/env python3
"""Render the full catalog (every discovered skill, plugin, marketplace, source repo) into the repo."""
import os, re, json, glob, collections, datetime

S = os.environ['SKILLS_WORKDIR']  # scratch dir with clones/, trees/, catalog.d/, sitemaps
ROOT = os.environ.get('REPO_ROOT', '.')
OUT = os.path.join(ROOT, 'catalog')


def key2repo(k):
    if k.startswith('gitlab.osti.gov_'):
        return 'gitlab.osti.gov/genesis/' + k.split('_', 1)[1]
    o, r = k.split('_', 1)
    return f'{o}/{r}'


def url_for(repo, path):
    if repo.startswith('gitlab.osti.gov/'):
        return f'https://{repo}/-/tree/HEAD/{path}'
    return f'https://github.com/{repo}/tree/HEAD/{path}' if path else f'https://github.com/{repo}'


def clean(s, n=220):
    s = re.sub(r'[\x00-\x1f\x7f]+', ' ', (s or '')).strip()
    s = re.sub(r'\s+', ' ', s)
    return s[:n] + ('…' if len(s) > n else '')


def shard(repo):
    c = repo[0].lower()
    return c if c.isalpha() else '0-9'


os.makedirs(os.path.join(OUT, 'skills'), exist_ok=True)

# ---- load catalog
recs = []
for f in sorted(glob.glob(os.path.join(S, 'catalog.d', '*.jsonl'))):
    for ln in open(f):
        recs.append(json.loads(ln))
vend = {}
if os.path.exists(os.path.join(S, 'vendored.jsonl')):
    for ln in open(os.path.join(S, 'vendored.jsonl')):
        j = json.loads(ln)
        if j['status'] == 'ok':
            vend[(j['key'], j['path'])] = j['target']
quar = set()
for f in ('quarantine.jsonl', 'quarantine_vendor.jsonl'):
    p = os.path.join(S, f)
    if os.path.exists(p):
        for ln in open(p):
            j = json.loads(ln)
            quar.add((j['repo'].lower(), j['path']))
for ln in open(os.path.join(S, 'vendored.jsonl')) if os.path.exists(os.path.join(S, 'vendored.jsonl')) else []:
    j = json.loads(ln)
    if j['status'] == 'quarantine':
        quar.add((j['repo'].lower(), j['path']))

# order: vendored first, then everything else; dedupe exact copies by content hash
SEV = {'base64-to-shell', 'paste-site-payload', 'reverse-shell', 'password-protected-archive', 'credential-harvest',
       'clawhavoc-indicator', 'gatekeeper-bypass', 'hide-from-user'}
OFFICIAL = {l.strip().lower().split('/')[0] for l in open(os.path.join(S, 'official_repos.txt')) if '/' in l} | {'anthropics', 'google-deepmind', 'google', 'openai', 'nvidia', 'microsoft', 'gitlab.osti.gov', 'github', 'aws', 'awslabs', 'googleworkspace', 'google-gemini', 'forcedotcom', 'dotnet', 'trailofbits'}
import hashlib
EXMAP = {}
_exroot = os.path.join(os.environ.get('BASELINE_REPO', '.'), '.claude', 'skills')
for _d in os.listdir(_exroot):
    for _dp, _dn, _fn in os.walk(os.path.join(_exroot, _d)):
        if 'SKILL.md' in _fn:
            _t = open(os.path.join(_dp, 'SKILL.md'), errors='ignore').read()
            EXMAP.setdefault(hashlib.sha1(re.sub(r'\s+', '', _t).encode('utf-8', 'ignore')).hexdigest(), _d)
            break
seen = {}
seen_nd = set()
rows = collections.defaultdict(list)
per_repo = collections.defaultdict(collections.Counter)
dup_count = 0
quar_rows = []
recs.sort(key=lambda r: (0 if (r['repo'], r['path']) in vend else 1, r['repo'], r['path']))
for r in recs:
    repo = key2repo(r['repo'])
    per_repo[repo][r['kind']] += 1
    per_repo[repo]['date'] = 0
    if r['kind'] != 'skill':
        continue
    if r['hash'] in seen:
        dup_count += 1
        continue
    seen[r['hash']] = 1
    nd = (r['name'].strip().lower(), re.sub(r'\s+', ' ', r['description'].strip().lower()))
    if nd[1] and nd in seen_nd and (r['repo'], r['path']) not in vend:
        dup_count += 1
        continue
    seen_nd.add(nd)
    q = (r['repo'], r['path']) not in vend and repo.lower().split('/')[0] not in OFFICIAL and ((repo.lower(), r['path']) in quar or bool(set(r['flags']) & SEV))
    if q:
        quar_rows.append((repo, r['path'], r['name'], ','.join(r['flags'])))
        continue
    local = vend.get((r['repo'], r['path']), '') or EXMAP.get(r['hash'], '')
    rows[shard(repo)].append((clean(r['name'], 80), repo, r['dir'], clean(r['description']), local))

total = 0
for sh, rs in sorted(rows.items()):
    rs.sort(key=lambda x: (x[1].lower(), x[0].lower()))
    total += len(rs)
    with open(os.path.join(OUT, 'skills', f'{sh}.tsv'), 'w') as f:
        f.write('name\trepo\tpath\tdescription\tvendored_as\n')
        for x in rs:
            f.write('\t'.join(x) + '\n')

# ---- sources
dates = {}
for tf in glob.glob(os.path.join(S, 'trees', '*.txt')):
    k = os.path.basename(tf)[:-4]
    with open(tf) as fh:
        l = fh.readline()
    dates[key2repo(k)] = l.split(' ', 1)[1].strip()[:10] if l.startswith('#DATE') else ''
with open(os.path.join(OUT, 'sources.tsv'), 'w') as f:
    f.write('repo\tlast_commit\tskills\tagents\tcommands\n')
    for repo in sorted(per_repo, key=str.lower):
        c = per_repo[repo]
        if c['skill'] + c['agent'] + c['command'] == 0:
            continue
        f.write(f"{repo}\t{dates.get(repo, '')}\t{c['skill']}\t{c['agent']}\t{c['command']}\n")

# ---- marketplaces + plugins (every .claude-plugin/marketplace.json found)
mk_rows, pl_rows = [], []
for mf in glob.glob(os.path.join(S, 'clones', '*', '.claude-plugin', 'marketplace.json')):
    k = mf.split(os.sep)[-3]
    repo = key2repo(k)
    try:
        j = json.load(open(mf, errors='ignore'))
    except Exception:
        continue
    plugins = j.get('plugins') or []
    if not isinstance(plugins, list):
        continue
    mk_rows.append((repo, clean(j.get('name', ''), 60), len(plugins), clean((j.get('metadata') or {}).get('description', '') if isinstance(j.get('metadata'), dict) else '', 160)))
    for p in plugins:
        if not isinstance(p, dict):
            continue
        s = p.get('source')
        src = s if isinstance(s, str) else (s.get('url') or s.get('repo') or '') + ((' :: ' + s.get('path')) if isinstance(s, dict) and s.get('path') else '') if isinstance(s, dict) else ''
        pl_rows.append((clean(p.get('name', ''), 80), repo, clean(j.get('name', ''), 60), clean(str(p.get('category', '')), 30), clean(p.get('description', ''), 220), clean(str(src), 160)))
mk_rows.sort(key=lambda x: x[0].lower())
pl_rows.sort(key=lambda x: (x[1].lower(), x[0].lower()))
with open(os.path.join(OUT, 'marketplaces.tsv'), 'w') as f:
    f.write('repo\tmarketplace_name\tplugins\tdescription\n')
    for x in mk_rows:
        f.write('\t'.join(map(str, x)) + '\n')
with open(os.path.join(OUT, 'plugins.tsv'), 'w') as f:
    f.write('plugin\tmarketplace_repo\tmarketplace_name\tcategory\tdescription\tsource\n')
    for x in pl_rows:
        f.write('\t'.join(x) + '\n')
with open(os.path.join(OUT, 'quarantined.tsv'), 'w') as f:
    f.write('repo\tpath\tname\tflags\n')
    for x in sorted(quar_rows):
        f.write('\t'.join(x) + '\n')

stats = dict(unique_skills=total, exact_duplicate_copies=dup_count, source_repos=sum(1 for r in per_repo if sum(per_repo[r][k] for k in ('skill', 'agent', 'command'))),
             marketplaces=len(mk_rows), marketplace_plugins=len(pl_rows), quarantined=len(quar_rows),
             skill_files_seen=sum(1 for r in recs if r['kind'] == 'skill'),
             vendored=len(vend), generated=datetime.date.today().isoformat())
json.dump(stats, open(os.path.join(OUT, 'stats.json'), 'w'), indent=1)
print(stats)
