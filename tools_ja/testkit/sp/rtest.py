import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom, free, out = sys.argv[1], sys.argv[2], sys.argv[3]
states = sys.argv[4:]
g = GBA(rom)
seq_menu = []
res = open(out, 'w')
def P(k, n=1, w=20):
    for _ in range(n):
        g.press(k, 6, 10); g.run(w)
tot = 0
for st in states:
    g.load_state(st)
    g.hold('none')
    g.rwatch(free)
    g.run(60)
    P('A', 6, 40)
    P('B', 3, 20)
    for i in range(9):
        P('START', 1, 30)
        P('DOWN', i, 8)
        P('A', 1, 90)
        P('A', 2, 40)
        P('RIGHT', 2, 30)
        P('DOWN', 2, 20)
        P('B', 4, 30)
    for k in ('UP', 'LEFT', 'DOWN', 'RIGHT'):
        g.hold(k); g.run(70); g.hold('none'); P('A', 3, 30); P('B', 2, 20)
    g.run(60)
    tmp = f'{JJP_SCR}/sp/rt/_%d.log' % os.getpid()
    n = g.rlog(tmp)
    tot += n
    lines = open(tmp).read().splitlines()
    res.write('%s %d\n' % (os.path.basename(st), n))
    for l in sorted(set(lines))[:50]:
        res.write('  ' + l + '\n')
    res.flush()
    g.shot(f'{JJP_SCR}/sp/rt/%s.png' % os.path.basename(st))
print('total', tot)
