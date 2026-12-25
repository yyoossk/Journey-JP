"""python3 trophy_w.py ROM : トロフィーの 表（0x4B2700 あたり、20 バイトずつ）の 説明の 行の 幅を ゲームの GetStringWidth で はかる"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_TK}/fixw')
from emu import E
from charmap import decj
rom = sys.argv[1]; e = E(rom); d = e.d
R = 0x08000000; LB = 0x0203F800
def u32(o): return struct.unpack_from('<I', d, o)[0]
def sget(p): o = p - R; return d[o:d.index(b'\xff', o)]
def width(font, bs): e.wbytes(LB, bs + b'\xff'); return e.call(0x08275225, font, LB, 0)
# 表の はじめを さがす：名前・説明の ポインタが 20 バイトおきに つづく所
a = 0x4B280C
while True:
    b = a - 20
    if R <= u32(b) < R + len(d) and R <= u32(b + 4) < R + len(d): a = b
    else: break
rows = []
while R <= u32(a) < R + len(d) and R <= u32(a + 4) < R + len(d):
    rows.append((a, sget(u32(a)), sget(u32(a + 4)))); a += 20
font = int(sys.argv[2]) if len(sys.argv) > 2 else 0
W = int(sys.argv[3]) if len(sys.argv) > 3 else 0
print(len(rows), 'entries, font', font)
for a, nm, ds in rows:
    ls = ds.split(b'\xfe')
    ws = [width(font, l) for l in ls]; wn = width(font, nm)
    flag = '  <-- over' if W and (max(ws) > W) else ''
    print('%X\t%3d\t%s\t%s\t%s%s' % (a, wn, decj(nm), ws, decj(ds).replace('\n', '|'), flag))
