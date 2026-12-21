"""TALOD wiki ignore list: articles owned by other members (Balisca, Balboa, Burawa, Zong).

The titles are in wiki_ignore.txt. A line starting with "!" is an exception that may be pushed.
is_ignored() returns the reason a page is protected, or None.
"""
import os
import re

LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiki_ignore.txt')
COUNTRIES = ('balisca', 'balboa', 'burawa', 'zong')
STEMS = re.compile(r'\b(balisc|balbo|buraw|zong)', re.IGNORECASE)


def _norm(title):
    return re.sub(r'[\s_]+', ' ', title).strip().lower()


def _load():
    blocked, allowed = set(), set()
    with open(LIST, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                (allowed if line.startswith('!') else blocked).add(_norm(line.lstrip('!')))
    return blocked, allowed


def is_ignored(title, filepath='', content=''):
    blocked, allowed = _load()
    if _norm(title) in allowed:
        return None
    if _norm(title) in blocked:
        return 'listed in wiki_ignore.txt'
    parts = os.path.abspath(filepath).lower().split(os.sep) if filepath else []
    if 'countries' in parts[:-1] and parts[parts.index('countries') + 1] in COUNTRIES:
        return 'file is in a protected country folder'
    if STEMS.search(title):
        return 'title names a protected country'
    if any(STEMS.search(c) for c in re.findall(r'\[\[\s*Category:([^\]|]+)', content, re.IGNORECASE)):
        return 'categorised under a protected country'
    return None
