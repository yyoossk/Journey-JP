"""python3 descscan.py ROM : 説明の 窓に 入るか（ゲームの 関数で 折り返して 幅を はかる）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_TK}/fixw')
from emu import E, BUF, OUT
from charmap import decj, dec
rom = sys.argv[1]
e = E(rom); d = e.d
EN = open(f'{JJP_ROOT}/roms/journey_v104.gba', 'rb').read()
R = 0x08000000
LB = 0x0203F800
def sget(b, p):
    o = p - R
    if not (0 <= o < len(b)): return None
    return b[o:b.index(b'\xff', o)]
def width(font, bs):
    e.wbytes(LB, bs + b'\xff'); return e.call(0x08275225, font, LB, 0)
def lines_of(bs):
    out = [[]]
    i = 0
    from charmap import FC_ARGS
    while i < len(bs):
        c = bs[i]
        if c in (0xFE, 0xFA, 0xFB): out.append([]); i += 1; continue
        if c == 0xFC: n = 2 + FC_ARGS[bs[i + 1]]; out[-1] += bs[i:i + n]; i += n; continue
        if c in (0xFD, 0xF9, 0xF8): out[-1] += bs[i:i + 2]; i += 2; continue
        out[-1].append(c); i += 1
    return [bytes(x) for x in out]
def wrap(bs, W, font=0xC):
    e.wbytes(BUF, bs + b'\xff')
    ls = e.call(0x08275865, 12, 2)
    f = e.call(0x08271F51, OUT, 0xC8, W, font, BUF, ls)
    return f, e.rstr(OUT)
def popup(bs):
    e.wbytes(BUF, bs + b'\xff')
    e.call(0x0819D0D1, BUF)
    e.call(0x0819D759, BUF, 196, 2, 0, 1)
    return e.rstr(BUF)
bad = []
def chk(kind, i, en, bs, tag, font, W, maxl, out):
    ls = lines_of(out)
    ws = [width(font, l) for l in ls]
    if len(ls) > maxl or max(ws) > W:
        bad.append((kind, i, tag, len(ls), max(ws), W, decj(bs), decj(out), en))
seen = {}
def item_desc(i):
    p = struct.unpack_from('<I', d, IB + 0xC + 0x30 * i)[0]; pe = struct.unpack_from('<I', EN, 0x8C8530 + 0x30 * min(i,983))[0]
    return sget(d, p), (dec(sget(EN, pe)) if sget(EN, pe) else '')
IB = struct.unpack_from('<I', d, 0x1C8)[0] - R
for i in range(1, 1014):
    bs, en = item_desc(i)
    if not bs: continue
    f, out = wrap(bs, 0x8D); chk('item', i, en, bs, 'bag141', f, 0x8D, 2, out)
    out = popup(bs); chk('item', i, en, bs, 'popup196', 0, 196, 2, out)
for i in range(1, 949):
    p = struct.unpack_from('<I', d, 0x96F6C4 + 0x40 * i)[0]; pe = struct.unpack_from('<I', EN, 0x96F6C4 + 0x40 * i)[0]
    bs = sget(d, p)
    if not bs: continue
    en = dec(sget(EN, pe))
    f, out = wrap(bs, 0x90); chk('move', i, en, bs, 'sum144', f, 0x90, 2, out)
for i in range(1, 320):
    slot = 0xF70EC8 - 0x1C + 0x1C * i + 0x14
    bs = sget(d, struct.unpack_from('<I', d, slot)[0]); 
    if not bs: continue
    en = dec(sget(EN, struct.unpack_from('<I', EN, slot)[0]))
    e.wbytes(BUF, bs + b'\xff')
    f = e.call(0x0827592D, BUF, 0xC, 0, 0x90)
    chk('abil', i, en, bs, 'sum144', f, 0x90, 1, bs)
for i in range(48):
    slot = 0x573F20 + 12 * i + 4
    bs = sget(d, struct.unpack_from('<I', d, slot)[0])
    if not bs: continue
    en = dec(sget(EN, struct.unpack_from('<I', EN, slot)[0]))
    f, out = wrap(bs, 0x88); chk('cont', i, en, bs, 'sum136', f, 0x88, 2, out)
    f, out = wrap(bs, 0x8D); chk('cont', i, en, bs, 'w141', f, 0x8D, 2, out)
import collections
print(collections.Counter((b[0], b[2]) for b in bad))
for b in bad: print('\t'.join(map(str, b)).replace('\\n', '|'))
