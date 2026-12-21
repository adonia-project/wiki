# -*- coding: utf-8 -*-
"""Merge the staged full-wiki pull into the articles/ tree.
Usage: python merge_pull.py [--dry-run] [--wiki-wins]
Default: keep local files whose mtime is newer than the wiki edit (protects unpushed work).
Routing: country category or title prefix -> articles/Countries/<Country>/ ; else articles/Other/
"""
import json, os, sys, re, datetime, shutil, collections, subprocess
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

STAGE = r'B:\02_GIT CONNECTED\wiki\pulls\2026-12-15_full_wiki'
ROOT = r'B:\02_GIT CONNECTED\wiki\articles'
DRY = '--dry-run' in sys.argv
WIKI_WINS = '--wiki-wins' in sys.argv

man = json.load(open(os.path.join(STAGE, 'manifest.json'), encoding='utf-8'))
pages = man['pages']

def norm(s):
    return re.sub(r'[\s_]+', ' ', s).strip().lower()

# existing country folders
countries = {}
cdir = os.path.join(ROOT, 'Countries')
if os.path.isdir(cdir):
    for name in os.listdir(cdir):
        if os.path.isdir(os.path.join(cdir, name)):
            countries[norm(name)] = name
# also Former_Countries
fdir = os.path.join(ROOT, 'Former_Countries')
if os.path.isdir(fdir):
    for name in os.listdir(fdir):
        if os.path.isdir(os.path.join(fdir, name)):
            countries.setdefault(norm(name), name)

def safe(title):
    t = title.replace('/', '_').replace('\\', '_')
    t = re.sub(r'[<>:"|?*]', '_', t)
    return t.strip('. ') or 'unnamed'

def local_index():
    idx = {}
    for dp, dn, fns in os.walk(ROOT):
        for fn in fns:
            if fn.endswith('.mediawiki'):
                idx.setdefault(fn[:-len('.mediawiki')], []).append(os.path.join(dp, fn))
    return idx

idx = local_index()
idx_norm = {}
for k, v in idx.items():
    idx_norm.setdefault(norm(k), []).extend(v)

def route(pg):
    """Return destination directory for a new mainspace page."""
    for c in pg['cats']:
        cn = norm(c)
        if cn in countries:
            return os.path.join(ROOT, 'Countries', countries[cn])
    t = pg['title']
    for cn, real in countries.items():
        if cn and (norm(t).startswith(cn + ' ') or (' ' + cn) in norm(t)):
            return os.path.join(ROOT, 'Countries', real)
    return os.path.join(ROOT, 'Other')

# never overwrite files with uncommitted edits; back up everything else before overwriting
REPO = os.path.dirname(ROOT)
BACKUP = os.path.join(REPO, 'Temp', 'merge_backup_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
_st = subprocess.run(['git', '-C', REPO, 'status', '--porcelain', '-z', '--no-renames'],
                     capture_output=True, check=True).stdout.decode('utf-8').split('\0')
PROTECTED = {os.path.normcase(os.path.join(REPO, x[3:])) for x in _st if x and x[:2] != '??'}

def protected(path):
    return os.path.normcase(path) in PROTECTED

def backup(path):
    b = os.path.join(BACKUP, os.path.relpath(path, REPO))
    if os.path.exists(path) and not os.path.exists(b):
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copy2(path, b)

sys.path.insert(0, REPO)
from wiki_ignore import is_ignored

stats = collections.Counter()
kept, added, updated = [], [], []
for pg in pages:
    ns = pg['ns']
    src = os.path.join(STAGE, pg['file'])
    if not os.path.exists(src):
        continue
    try:
        live = open(src, encoding='utf-8').read()
    except Exception:
        continue
    title = pg['title']
    if is_ignored(title, content=live):
        stats['skipped_ignored'] += 1; continue
    if ns == 0 and live.lstrip().upper().startswith('#REDIRECT'):
        stats['skipped_redirect'] += 1; continue
    if ns == 0:
        paths = idx.get(title) or idx_norm.get(norm(title))
        if paths:
            lp = paths[0]
            try:
                loc = open(lp, encoding='utf-8').read()
            except Exception:
                loc = ''
            if loc.strip() == live.strip():
                stats['identical'] += 1; continue
            lm = os.path.getmtime(lp)
            lt = datetime.datetime.strptime(pg['ts'][:19], '%Y-%m-%dT%H:%M:%S').timestamp()
            if any(protected(p) for p in paths):
                stats['skipped_uncommitted'] += 1; print('  protected:', title); continue
            if not WIKI_WINS and lm > lt:
                kept.append((title, lp)); stats['kept_local'] += 1; continue
            if DRY:
                updated.append((title, lp, len(live))); stats['update'] += 1; continue
            for p in paths:
                backup(p)
                with open(p, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(live)
            updated.append((title, lp, len(live))); stats['update'] += 1
        else:
            dest = os.path.join(route(pg), safe(title) + '.mediawiki')
            if DRY:
                added.append((title, dest)); stats['add'] += 1; continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.exists(dest):
                stats['add_collision'] += 1
                dest = dest[:-len('.mediawiki')] + ' (wiki).mediawiki'
            with open(dest, 'w', encoding='utf-8', newline='\n') as f:
                f.write(live)
            added.append((title, dest)); stats['add'] += 1
    else:
        sub = {10: ('Templates', 'Template_'), 828: ('Modules', ''), 14: ('Categories', 'Category_'), 4: ('Project', '')}[ns]
        folder, prefix = sub
        name = title.split(':', 1)[1] if ':' in title else title
        dest = os.path.join(ROOT, folder, prefix + safe(name) + '.mediawiki')
        if os.path.exists(dest):
            try:
                if open(dest, encoding='utf-8').read().strip() == live.strip():
                    stats['%s_same' % folder] += 1; continue
            except Exception:
                pass
        if protected(dest):
            stats['skipped_uncommitted'] += 1; print('  protected:', title); continue
        if DRY:
            stats['%s_write' % folder] += 1; continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        backup(dest)
        with open(dest, 'w', encoding='utf-8', newline='\n') as f:
            f.write(live)
        stats['%s_write' % folder] += 1

print('DRY RUN' if DRY else 'APPLIED', '| wiki_wins =', WIKI_WINS)
for k, v in sorted(stats.items()):
    print('  %-16s %d' % (k, v))
print()
print('routing of new pages (top 15):')
rc = collections.Counter(os.path.relpath(os.path.dirname(d), ROOT) for t, d in added)
for k, v in rc.most_common(15):
    print('   %-45s %d' % (k, v))
with open(r'B:\02_GIT CONNECTED\wiki\temp_merge_report.txt', 'w', encoding='utf-8') as f:
    f.write('kept_local (%d):\n' % len(kept))
    for t, p in kept: f.write('  %s | %s\n' % (t, p))
    f.write('\nadded (%d):\n' % len(added))
    for t, d in added: f.write('  %s -> %s\n' % (t, os.path.relpath(d, ROOT)))
    f.write('\nupdated (%d):\n' % len(updated))
    for t, p, n in updated: f.write('  %s | %s | %d bytes\n' % (t, os.path.relpath(p, ROOT), n))
print('report written to temp_merge_report.txt')
