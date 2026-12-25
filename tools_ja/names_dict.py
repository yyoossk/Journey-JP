# ポケモン・技・道具・特性の 英語→日本語 の対応表を作る
#   英語：pokeemerald-expansion 1.17.2（Journey と同じ版）
#   日本語：HeartSoul-JP（expansion 1.15.2 を日本語化したもの）
# 同じ定数（SPECIES_〜・MOVE_〜 など）どうしを結ぶ。
#   python3 -I tools_ja/names_dict.py [<expansion 1.17.2> <HeartSoul-JP>]（初期値 ext/exp117・ext/HeartSoul-JP。setup.sh が よぶ）
# → work/names_dict.json（{種類: {英語: 日本語}}）と、日本語が見つからないものの一覧 work/names_missing.json
import os, sys, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parse_data import parse

_EXT = os.environ.get('JJP_EXT') or os.path.join(HERE, '..', 'ext')
EXP, HNS = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (os.path.join(_EXT, 'exp117'), os.path.join(_EXT, 'HeartSoul-JP'))
for _d in (EXP, HNS):
    if not os.path.isdir(_d):
        raise SystemExit('%s が ない（tools_ja/setup.sh で 取ってくる）' % _d)
SETS = {
    'species': ('src/data/pokemon/species_info/gen_*.h', ('speciesName', 'categoryName', 'description')),
    'moves': ('src/data/moves_info.h', ('name', 'description')),
    'items': ('src/data/items.h', ('name', 'pluralName', 'description')),
    'abilities': ('src/data/abilities.h', ('name', 'description')),
}


def norm_jp(s):
    # HeartSoul-JP では全角スペース（　）を区切りに使っている。ROM の文字コードでは 00
    return s.replace('　', ' ')


out, missing = {}, {}
for key, (pat, fields) in SETS.items():
    en = parse(sorted(glob.glob(os.path.join(EXP, pat))), fields)
    jp = parse(sorted(glob.glob(os.path.join(HNS, pat))), fields)
    dic = out.setdefault(key, {})
    miss = missing.setdefault(key, {})
    for const, e in en.items():
        for f, s in e.items():
            j = jp.get(const, {}).get(f)
            if j and j != s and any(ord(c) > 0x3000 for c in j):
                dic.setdefault(s, norm_jp(j))
            elif s not in dic:
                miss[s] = const + '.' + f
    for s in list(miss):
        if s in dic:
            del miss[s]
os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, '..', 'work', 'names_dict.json'), 'w'), ensure_ascii=False, indent=0)
json.dump(missing, open(os.path.join(HERE, '..', 'work', 'names_missing.json'), 'w'), ensure_ascii=False, indent=0)
for k in out:
    print(k, '対応', len(out[k]), 'なし', len(missing[k]))
