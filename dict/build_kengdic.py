"""Builds en.json (English -> Korean) and ko.json (Korean -> English) from kengdic.tsv.

kengdic: https://github.com/garfieldnate/kengdic (MPL 2.0 or LGPL 2.0+).
Usage: python3 build_kengdic.py path/to/kengdic.tsv
"""
import csv, json, re, sys, collections

LEVEL = {'A': 0, 'B': 1, 'C': 2, 'D': 3}  # kengdic's word levels: A is the most basic

def items(gloss):
    out = []
    for it in re.split(r'[;,/]', gloss):
        it = re.sub(r'\([^)]*\)', '', it).strip().lower()
        it = re.sub(r'^(to|a|an|the) ', '', it).strip()
        if it:
            out.append(it)
    return out

rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8'), delimiter='\t'))
en, ko = collections.defaultdict(list), collections.defaultdict(list)
for r in rows:
    word, gloss = r['surface'].strip(), re.sub(r'\s+', ' ', r['gloss']).strip()
    if not word or not gloss or not re.search('[가-힣]', word):
        continue
    its = items(gloss)
    for pos, it in enumerate(its):
        if re.fullmatch(r"[a-z][a-z' -]*", it) and len(it.split()) <= 3:
            en[it].append((LEVEL.get(r['level'], 4), pos, len(its), len(word), word))
    ko[word].append(gloss)

def best(cands):
    cands = sorted(cands)
    graded = [c for c in cands if c[0] < 4]
    words = []
    # When some Korean words carry a level, the rest are mostly rare senses: leave them out.
    for c in graded or cands:
        if c[4] not in words:
            words.append(c[4])
    return words[:3]

out = {'en.json': {k: best(v) for k, v in en.items()},
       'ko.json': {k: list(dict.fromkeys(v))[:3] for k, v in ko.items()}}
for name, data in out.items():
    with open(name, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print(name, len(data))
