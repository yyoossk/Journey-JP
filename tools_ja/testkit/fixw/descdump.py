"""python3 descdump.py JPROM > out.tsv : 道具・わざ・とくせい・コンテストの説明の 行数と 各行の幅"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, json
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from charmap import dec, decj
W = {int(k): v for k, v in json.load(open(f'{JJP_SCR}/fixw/wtab.json')).items()}
EN = open(f'{JJP_ROOT}/roms/journey_v104.gba', 'rb').read()
d = open(sys.argv[1], 'rb').read()
R = 0x08000000
def s_at(b, p):
    p -= R
    if not (0 <= p < len(b)): return None
    e = b.index(b'\xff', p); return b[p:e]
def lines(bs, font=0):
    out = [[0]]; i = 0
    while i < len(bs):
        c = bs[i]
        if c in (0xFE, 0xFA, 0xFB): out.append([0]); i += 1; continue
        if c == 0xFC:
            from charmap import FC_ARGS
            i += 2 + FC_ARGS[bs[i + 1]]; continue
        if c == 0xFD: out[-1][0] += 48; i += 2; continue   # 名前は 6字ぶんと見る
        if c == 0xF9: out[-1][0] += 8; i += 2; continue
        out[-1][0] += W[font][c]; i += 1
    return [x[0] for x in out]
rows = []
def add(kind, i, slot):
    pj = struct.unpack_from('<I', d, slot)[0]; pe = struct.unpack_from('<I', EN, slot)[0]
    bj, be = s_at(d, pj), s_at(EN, pe)
    if not bj: return
    ls = lines(bj)
    rows.append((kind, i, max(ls), len(ls), '/'.join(map(str, ls)), decj(bj), dec(be) if be else ''))
for i in range(984): add('item', i, 0x8C8538 - 8 + 0x30 * i)
for i in range(1, 1000):
    v = struct.unpack_from('<I', EN, 0x96F6C4 + 0x40 * i)[0]
    if not (R <= v < R + 0x2000000): break
    add('move', i, 0x96F6C4 + 0x40 * i)
for i in range(1, 320): add('abil', i, 0xF70EC8 - 0x1C + 0x1C * i + 0x14)
for i in range(48): add('cont', i, 0x573F20 + 12 * i + 4)
for r in rows: print('\t'.join(map(str, r)))
