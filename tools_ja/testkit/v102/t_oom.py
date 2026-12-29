"""たたかいの なかで てもち・バッグを ひらいて もどる：python3 t_oom.py [ステート …]（mkstates.py の あと）
  jp・e4（・V102_OLD が あれば old）で 5 とおり：party_back（ひらいて そのまま もどる）・party_switch（いれかえ）・
  party_summary（つよさを みる → もどる）・bag_back（バッグ）・party_x20（20 回 ひらいて とじる）。
  「OUT OF MEMORY」の 画面（CB2 0x8219289）に なったら CRASH。slack＝ヒープの 終わりから 一度も 書かれなかった バイト（watch）
  ひんしの いれかえは t_faint.py"""
from common import *
import subprocess
T = {
    'party_back': 'D W30 A W120 B W120 W200',
    'party_switch': 'D W30 A W120 D W30 A W60 A W300 A W100',
    'party_summary': 'D W30 A W120 A W60 D W30 A W200 R W60 R W60 R W60 B W200 B W200 B W200 W200',
    'bag_back': 'R W30 A W120 R W30 R W30 L W30 B W120 W200',
    'party_x20': 'D W30 A W120 B W120 U W30 ' * 20,
}
if len(sys.argv) > 2 and sys.argv[1] == '--one':
    t, st, seq = sys.argv[2], sys.argv[3], T[sys.argv[4]]
    M = f.M(st, (t,), tag='oom%s%s%s' % (t, st, sys.argv[4])); g = M.G[t]; rom = f.V[t]['rom']; size = HEAP_SIZE[t]
    he = g.r32(HEAP_PTR) + size
    g.watch(he - 0x8000, he)
    for k in seq.split():
        if k.startswith('W'):
            g.run(int(k[1:])); continue
        g.press(f.KM[k], 6, 20); g.run(40)
    lf = f'{DIR}/_wl_{os.getpid()}.txt'; g.wlog(lf); mx = he - 0x8000
    for l in open(lf):
        p = l.split()
        if len(p) > 1:
            a = int(p[1], 16)
            if he - 0x8000 <= a < he: mx = max(mx, a)
    os.remove(lf)
    _, fr, big = heap(g, rom, size)
    g.shot(f'{SH}/oom_{st}_{sys.argv[4]}_{t}.png')
    print('%s %s %-14s cb2 %08X あき %5X いちばん大きい %5X slack %5X %s' % (
        t, st, sys.argv[4], M.cb2(t), fr, big, he - mx - 1, 'CRASH' if M.cb2(t) == CB2_ASSERT else 'OK'))
    sys.exit()
sts = sys.argv[1:] or ['act', 'wcave', 'wcave2', 'wout']
vers = ['jp', 'e4'] + (['old'] if f.V['old']['rom'] else [])
ps = [subprocess.Popen([sys.executable, __file__, '--one', t, st, k], stdout=subprocess.PIPE, text=True)
      for st in sts for t in vers for k in T]
for p in ps:
    print(p.communicate()[0].strip())
