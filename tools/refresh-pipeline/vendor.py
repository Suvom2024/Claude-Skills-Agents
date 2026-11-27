#!/usr/bin/env python3
"""Vendor planned skills/agents/commands into the repo with filtering + security scan.

usage: vendor.py [max_workers]
Reads plan.jsonl; writes vendored.jsonl and quarantine_vendor.jsonl.
"""
import os, re, sys, json, shutil, subprocess, collections, concurrent.futures as cf

S = os.environ['SKILLS_WORKDIR']  # scratch dir with clones/, trees/, catalog.d/, sitemaps
REPO = os.path.join(os.environ.get('REPO_ROOT', '.'), '.claude')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location('cat', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'catalog.py'))
cat = importlib.util.module_from_spec(spec); spec.loader.exec_module(cat)

TEXT_EXT = {'.md', '.mdx', '.txt', '.py', '.sh', '.bash', '.zsh', '.ps1', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx',
            '.json', '.jsonc', '.yaml', '.yml', '.toml', '.html', '.htm', '.css', '.scss', '.xml', '.xsd', '.csv',
            '.tsv', '.sql', '.rb', '.go', '.rs', '.java', '.kt', '.swift', '.c', '.h', '.cpp', '.hpp', '.cs', '.php',
            '.lua', '.r', '.svg', '.ini', '.cfg', '.conf', '.j2', '.jinja', '.tmpl', '.tpl', '.hbs', '.mustache',
            '.graphql', '.gql', '.proto', '.tf', '.hcl', '.vue', '.svelte', '.astro', '.dart', '.ex', '.exs', '.scala',
            '.pl', '.m', '.ipynb', '.env', '.example', '.lock', '.mmd', '.dot', '.puml', '.tex', '.bib', '.rst', '.adoc'}
ASSET_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.ttf', '.otf', '.woff', '.woff2', '.docx', '.pptx', '.xlsx',
             '.pdf', '.ico'}
NOEXT_OK = {'LICENSE', 'LICENCE', 'NOTICE', 'Makefile', 'Dockerfile', 'README', 'COPYING', 'Gemfile', 'Procfile'}
NEG = ['!*.zip', '!*.tar', '!*.tgz', '!*.gz', '!*.bz2', '!*.xz', '!*.7z', '!*.rar', '!*.mp4', '!*.mov', '!*.webm',
       '!*.avi', '!*.mkv', '!*.mp3', '!*.wav', '!*.flac', '!*.ogg', '!*.m4a', '!*.exe', '!*.dll', '!*.so', '!*.dylib',
       '!*.bin', '!*.wasm', '!*.jar', '!*.class', '!*.onnx', '!*.pt', '!*.pth', '!*.safetensors', '!*.ckpt', '!*.pkl',
       '!*.npy', '!*.npz', '!*.h5', '!*.parquet', '!*.feather', '!*.db', '!*.sqlite', '!*.psd', '!*.sketch',
       '!*.fig', '!*.iso', '!*.dmg', '!*.pkg', '!*.deb', '!*.rpm', '!*.msi', '!*.apk', '!*.ipa', '!*.pyc',
       '!*.blend', '!*.fbx', '!*.glb', '!*.gltf', '!*.obj', '!*.tiff', '!*.tif', '!*.bmp', '!*.heic', '!*.raw',
       '!**/node_modules/', '!**/.venv/', '!**/venv/', '!**/__pycache__/', '!**/.git/', '!**/dist/', '!**/.next/']
MAX_TEXT = 300_000
MAX_ASSET = 1_000_000
MAX_SKILL = 6_000_000
ROOT_SUBDIRS = ['scripts', 'references', 'reference', 'assets', 'templates', 'resources', 'examples', 'lib', 'bin',
                'docs', 'rules', 'prompts', 'agents', 'data', 'config', 'tools', 'src']
SEVERE = {'base64-to-shell', 'paste-site-payload', 'reverse-shell', 'password-protected-archive',
          'credential-harvest', 'clawhavoc-indicator', 'gatekeeper-bypass', 'hide-from-user', 'long-base64-blob'}


def git(d, *a, timeout=900):
    return subprocess.run(['git', '-C', d] + list(a), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout, env=dict(os.environ, GIT_TERMINAL_PROMPT='0'))


def checkout_dirs(key, dirs):
    d = os.path.join(S, 'clones', key)
    pats = ['**/SKILL.md', '**/agents/*.md', '**/commands/**/*.md', '**/commands/*.md', '**/.claude-plugin/*.json']
    for sd in sorted(dirs):
        if sd == '':
            pats += ['/*', '!/*/'] + [f'/{x}/**' for x in ROOT_SUBDIRS]
        else:
            pats.append('/' + sd.replace('\\', '/') + '/**')
    pats += NEG
    with open(os.path.join(d, '.git', 'info', 'sparse-checkout'), 'w') as f:
        f.write('\n'.join(pats) + '\n')
    try:
        git(d, 'checkout', '-q')
    except subprocess.TimeoutExpired:
        return False
    return True


def is_security_topic(name, desc):
    return bool(re.search(r'inject|secur|red.?team|attack|guard|defen|jailbreak|threat|pentest|malware|exploit|safety|audit|vuln', (name + ' ' + desc), re.I))


def copy_skill(key, rec, official):
    croot = os.path.realpath(os.path.join(S, 'clones', key))
    src = os.path.normpath(os.path.join(S, 'clones', key, rec['dir']))
    if os.path.islink(src):
        rs = os.path.realpath(src)
        if rs.startswith(croot + os.sep) and os.path.isdir(rs):
            src = rs
    dst = os.path.join(REPO, 'skills', rec['target'])
    if os.path.exists(dst):
        return 'exists', []
    # nested skills inside this dir are separate skills -> exclude their subtrees
    nested = set()
    for dp, dn, fn in os.walk(src):
        if dp != src and 'SKILL.md' in fn:
            nested.add(dp)
    files, total, flags = [], 0, set()
    for dp, dn, fn in os.walk(src):
        dn[:] = [x for x in dn if not x.startswith('.') and x not in ('node_modules', '__pycache__', '.venv', 'venv', 'dist')
                 and os.path.join(dp, x) not in nested]
        if rec['dir'] == '' and dp == src:
            dn[:] = [x for x in dn if x in ROOT_SUBDIRS]
        for f in fn:
            if f.startswith('.') and f not in ('.env.example',):
                continue
            p = os.path.join(dp, f)
            if os.path.islink(p):
                rp = os.path.realpath(p)
                if not (rp.startswith(croot + os.sep) and os.path.isfile(rp)):
                    continue
            ext = os.path.splitext(f)[1].lower()
            try:
                sz = os.path.getsize(p)
            except OSError:
                continue
            if ext in TEXT_EXT or f in NOEXT_OK:
                if sz > MAX_TEXT and f != 'SKILL.md':
                    continue
                try:
                    t = open(p, encoding='utf-8', errors='ignore').read()
                except Exception:
                    continue
                for rx, n in cat.SUS:
                    if rx.search(t):
                        if n == 'raw-ip-url' and not re.search(r'https?://(?!(127\.|0\.0\.0\.0|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|169\.254\.))\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', t):
                            continue
                        flags.add(n)
            elif ext in ASSET_EXT:
                if sz > MAX_ASSET:
                    continue
            else:
                continue
            files.append((p, sz))
            total += sz
    sev = flags & SEVERE
    if 'prompt-injection' in flags and not is_security_topic(rec['name'], rec.get('description', '')):
        sev.add('prompt-injection')
    if 'pipe-to-shell-unknown-host' in flags and not official:
        sev.add('pipe-to-shell-unknown-host')
    if 'raw-ip-url' in flags and not official:
        sev.add('raw-ip-url')
    if sev and not official:
        return 'quarantine', sorted(sev)
    if not any(os.path.basename(p) == 'SKILL.md' and os.path.dirname(p) == src for p, _ in files):
        return 'missing', []
    if total > MAX_SKILL:  # keep docs/code, drop assets
        files = [(p, s) for p, s in files if os.path.splitext(p)[1].lower() not in ASSET_EXT]
    for p, _ in files:
        rel = os.path.relpath(p, src)
        o = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(o), exist_ok=True)
        shutil.copyfile(p, o)
    return 'ok', sorted(flags)


def copy_md(key, rec, official):
    src = os.path.join(S, 'clones', key, rec['path'])
    kind = 'agents' if rec['kind'] == 'agent' else 'commands'
    dst = os.path.join(REPO, kind, rec['target'])
    if os.path.exists(dst):
        return 'exists', []
    try:
        t = open(src, encoding='utf-8', errors='ignore').read()
    except Exception:
        return 'missing', []
    flags = {n for rx, n in cat.SUS if rx.search(t)}
    sev = flags & SEVERE
    if 'prompt-injection' in flags and not is_security_topic(rec['name'], rec.get('description', '')):
        sev.add('prompt-injection')
    if ('pipe-to-shell-unknown-host' in flags or 'raw-ip-url' in flags) and not official:
        sev |= flags & {'pipe-to-shell-unknown-host', 'raw-ip-url'}
    if sev and not official:
        return 'quarantine', sorted(sev)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w').write(t)
    return 'ok', sorted(flags)


def do_repo(key, recs):
    out = []
    skill_dirs = {r['dir'] for r in recs if r['kind'] == 'skill'}
    if skill_dirs:
        checkout_dirs(key, skill_dirs)
    d = os.path.join(S, 'clones', key)
    commit = git(d, 'rev-parse', 'HEAD').stdout.decode().strip()
    for r in recs:
        official = r['tier'] < 3
        st, fl = (copy_skill if r['kind'] == 'skill' else copy_md)(key, r, official)
        out.append(dict(r, status=st, flags=fl, commit=commit))
    return out


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    plan = [json.loads(l) for l in open(os.path.join(S, 'plan.jsonl'))]
    done = set()
    vf = os.path.join(S, 'vendored.jsonl')
    if os.path.exists(vf):
        for l in open(vf):
            j = json.loads(l)
            done.add((j['kind'], j['target']))
    byrepo = collections.defaultdict(list)
    for p in plan:
        if (p['kind'], p['target']) not in done:
            byrepo[p['key']].append(p)
    print('repos', len(byrepo), 'items', sum(map(len, byrepo.values())), flush=True)
    stats = collections.Counter()
    with open(vf, 'a') as fo, cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(do_repo, k, v): k for k, v in byrepo.items()}
        for i, fu in enumerate(cf.as_completed(futs)):
            try:
                res = fu.result()
            except Exception as e:
                print('ERR', futs[fu], e, flush=True)
                continue
            for r in res:
                stats[(r['kind'], r['status'])] += 1
                fo.write(json.dumps(r, ensure_ascii=False) + '\n')
            fo.flush()
            if i % 200 == 0:
                print(i, dict(stats), flush=True)
    print('DONE', dict(stats), flush=True)


if __name__ == '__main__':
    main()
