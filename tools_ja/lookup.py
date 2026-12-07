# 英語の名前（ポケモン・技・道具・特性）から日本語を引く
#   python3 -I tools_ja/lookup.py "Potion" "Thunderbolt" …
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
D = json.load(open(os.path.join(ROOT, 'work', 'names_dict.json')))
X = json.load(open(os.path.join(ROOT, 'tr', 'names_extra.json')))


def nk(s):
    return s.lower().replace('’', "'")


for q in sys.argv[1:]:
    hits = []
    for src in (D, X):
        for k, dd in src.items():
            for e, j in dd.items():
                if nk(e) == nk(q) or (len(q) > 3 and len(e) < 40 and nk(q) in nk(e)):
                    hits.append('%s: %s → %s' % (k, e, j))
    print(q, '：', '\n  '.join(sorted(set(hits))[:12]) or '見つからない')
