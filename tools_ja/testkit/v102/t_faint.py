"""ひんしに なって いれかえる：python3 t_faint.py [jp|e4|old] [ステート]（せんとうの HP を 1 に して わざを えらぶ）"""
from common import *
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
st = sys.argv[2] if len(sys.argv) > 2 else 'act'
M = f.M(st, (t,), tag='faint' + t); g = M.G[t]
B = 0x2002D4C
g.w16(B + 0x2A, 1)
for k in 'A A'.split():
    g.press('a', 6, 20); g.run(60)
for i in range(60):
    g.press('a', 6, 20); g.run(40)
    if M.cb2(t) == 0x08254DB1:
        break
pm = M.cb2(t) == 0x08254DB1
g.press('down', 6, 20); g.run(30); g.press('a', 6, 20); g.run(60); g.press('a', 6, 20); g.run(300)
_, fr, big = heap(g, f.V[t]['rom'], HEAP_SIZE[t])
g.shot(f'{SH}/faint_{st}_{t}.png')
print(t, st, 'てもちの 画面' if pm else 'てもちが 出ない', 'cb2 %08X あき %X いちばん大きい %X %s' % (
    M.cb2(t), fr, big, 'CRASH' if M.cb2(t) == CB2_ASSERT else 'OK'))
