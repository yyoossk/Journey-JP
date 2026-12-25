# sweep_g.py の ログの 文（raw）を 行ごとに GetStringWidth（0x8275224、字体 2）で はかって、ログに w を 書きこむ
#   （ゲームを 動かしながら よぶと こわれるので、ここで まとめて。ステートは どれでも よい）
#   JP_ROM=... FE_SS=... python3 widths.py [ログの フォルダ]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from f import *
from charmap import FC_ARGS
D = sys.argv[1] if len(sys.argv) > 1 else f'{JJP_SCR}/final_g/log'
GSW = 0x8275224; TMP = 0x02030000
m = M('home2', ('jp',), 'wd'); g = m.G['jp']
cache = {}
def width(line):
    if not line: return 0
    if line in cache: return cache[line]
    for k, x in enumerate(line + b'\xff'): g.w8(TMP + k, x)
    r = int(g.call(GSW, 2, TMP, 0).split()[0], 16)
    cache[line] = r
    return r
def lines(b):
    out = []; line = bytearray(); i = 0
    while i < len(b):
        x = b[i]
        if x in (0xFE, 0xFA, 0xFB): out.append(bytes(line)); line = bytearray(); i += 1; continue
        if x == 0xFC:
            n = FC_ARGS[b[i + 1]] if i + 1 < len(b) and b[i + 1] < len(FC_ARGS) else 0
            line += b[i:i + 2 + n]; i += 2 + n; continue
        if x in (0xFD, 0xF9, 0xF8): line += b[i:i + 2]; i += 2; continue
        line.append(x); i += 1
    out.append(bytes(line))
    return out
for f in sorted(glob.glob(D + '/*_jp.jsonl')):
    recs = [json.loads(l) for l in open(f)]
    for r in recs:
        for t in r['texts']:
            b = bytes.fromhex(t.get('raw', ''))
            t['w'] = [width(l) if l.strip(b'\x00') else 0 for l in lines(b)]
    with open(f, 'w') as fo:
        for r in recs: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
m.close()
print('ok', len(cache))
