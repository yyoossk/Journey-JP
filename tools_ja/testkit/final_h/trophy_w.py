"""python3 trophy_w.py ROM : トロフィーの 表（0x4B2700 あたり、20 バイトずつ）の 説明の 行の 幅を ゲームの GetStringWidth で はかる"""
import sys, struct
sys.path.insert(0, '/tmp/fixw')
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
