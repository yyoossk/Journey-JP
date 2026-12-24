# メガシンカした ポケモンの さかさしんか（トレーナー戦）：jp / e5 を くらべる
# python3 t5.py jp|e5 [rom] [タグ]（DMAX=1 で ダイマックスの リザードン）
from f import *
import sys
v = sys.argv[1]
rom = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
tag = 'mg_%s' % v + (sys.argv[3] if len(sys.argv) > 3 else '')
if rom: V[v]['rom'] = rom
BS = {'jp': 0x02002950, 'e5': 0x02005F10}[v]
m = M('home2', (v,), tag)
# 0：リザードン（リザードナイトX 0x122、はねる）、1：リザード、2：ミュウツー
setteam(m, [(6, [150, 0, 0, 0], 0x122), (5, [150, 0, 0, 0], 0), (150, [540, 396, 58, 105], 0)]); m.keys('W30')
g = m.G[v]
P = V[v]['party']
def spx(s):
    mm = m.rd(v, P + 100 * s, 100); pers, ot = struct.unpack_from('<II', mm, 0); key = pers ^ ot
    off = 0 if v == 'e5' else 12 * ORDER[0][pers % 24]
    w = struct.unpack_from('<I', mm, 0x20 + off)[0] ^ key
    return w & 0x7ff, struct.unpack_from('<HH', mm, 0x56)
def cs():
    bs = g.r32(BS)
    return [g.r16(bs + 0x32 + 8 * i) & 0x7ff for i in range(12)], g.r16(bs + 0x434), g.r8(bs + 0x30B)
if v == 'jp':
    j = g.r32(0x03000AD8); a = j + 0x63A; g.w8(a, g.r8(a) | 2)
print('start', [spx(s) for s in range(3)])
m.warp(35, 76, 6, 6, wait=150); g.press('up', 3, 10); g.run(5)
for k in range(12):
    g.press('a', 8, 20); g.run(40)
    if not m.in_ow(v): print('battle at', k); break
m.run(400)
b = V[v]['bmons']; fs = []; last = None; nfaint = 0
# メガシンカした ようすを つくる（ボタンの メガシンカは ハーネスでは でないので RAM で）：
# gBattleMons[0] を メガリザードンX（0x38B）、changedSpecies[0][0] = リザードン、activeGimmick = 1（メガ）
bs = g.r32(BS)
DMAX = os.environ.get('DMAX')
if DMAX:   # ダイマックスした リザードン（activeGimmick = 4）
    g.w8(bs + 0x30B, 4)
else:
    g.w16(b, 0x38B); g.w16(bs + 0x32, (g.r16(bs + 0x32) & 0xF800) | 6); g.w8(bs + 0x30B, 1)
print('inject', 'bm0', g.r16(b), 'cs', cs())
for k in range(90):
    sp = g.r16(b)
    if sp in (0x38B, 5, 6):
        if g.r16(b + 0x2A) > 1: g.w16(b + 0x2A, 1)
    if sp == 4:
        g.w16(b + 0xC, 53)
        if g.r16(b + 0x8c + 0x2A) > 1: g.w16(b + 0x8c + 0x2A, 1)
    g.press('a', 8, 20); g.run(40)
    f = '%s/%s_%03d.png' % (SH, tag, k); g.shot(f); fs.append(f)
    sp = g.r16(b)
    st = (sp, g.r16(b + 0x2A), g.r16(b + 0x2E))
    if sp != (last or (0,))[0]:
        print(k, 'bm0', st, 'party0', spx(0), 'cs', cs())
        last = st
    if m.in_ow(v) and k > 3: print('ow at', k); break
g.run(100)
sheet([[f] for f in fs], SH + '/%s.png' % tag, cols=8)
print('end', [spx(s) for s in range(3)])
