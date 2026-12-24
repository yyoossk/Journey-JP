import sys, os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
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
    tmp = '/tmp/sp/rt/_%d.log' % os.getpid()
    n = g.rlog(tmp)
    tot += n
    lines = open(tmp).read().splitlines()
    res.write('%s %d\n' % (os.path.basename(st), n))
    for l in sorted(set(lines))[:50]:
        res.write('  ' + l + '\n')
    res.flush()
    g.shot('/tmp/sp/rt/%s.png' % os.path.basename(st))
print('total', tot)
