# 日本版 FireRed の公式の文章（work/fr_us_jp.json）を tr/ja/fr_NNN.txt に先に入れる
#   python3 -I tools_ja/prefill_fr.py
# すでに訳がある場所はそのまま。制御コードが Journey の英語と合わないものは入れない
import os, sys, re, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_tr import read_tr, codes
from charmap import enc

ROOT = os.path.join(HERE, '..')


def nk(s):
    s = s.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\\[nlp]|\s|\{[^}]*\}|\$', '', s)


def clean(j):
    # 全角の数字・英字は半角のコードと同じ。日本版の「…」はそのまま
    return j


P = json.load(open(os.path.join(ROOT, 'work', 'fr_us_jp.json')))
PK = {}
for e, j in P.items():
    PK.setdefault(nk(e), (e, j))
os.makedirs(os.path.join(ROOT, 'tr', 'ja'), exist_ok=True)
tot = got = 0
for sp in sorted(glob.glob(os.path.join(ROOT, 'tr', 'src', 'fr_*.txt'))):
    jp_path = os.path.join(ROOT, 'tr', 'ja', os.path.basename(sp))
    have = read_tr(jp_path) if os.path.exists(jp_path) else {}
    src = read_tr(sp)
    for k, s in src.items():
        tot += 1
        if k in have:
            continue
        hit = PK.get(nk(s))
        if not hit:
            continue
        j = clean(hit[1])
        if codes(j) != codes(s):
            continue
        try:
            enc(j)
        except Exception:
            continue
        have[k] = j
        got += 1
    with open(jp_path, 'w', encoding='utf-8') as f:
        for k in src:
            if k in have:
                f.write('@@ %s\n%s\n\n' % (k, have[k]))
print('公式の文章を入れた', got, '/', tot)
