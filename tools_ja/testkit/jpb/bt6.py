import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,t,st=sys.argv[1],sys.argv[2],sys.argv[3]
g=GBA(rom); g.load_state(st)
g.press('A'); g.run(150)
for n in range(10):
    g.press('up'); g.run(10); g.press('right'); g.run(20)
    g.shot('/tmp/jpb/L%s_%02da.png'%(t,n))
    g.press('A'); g.run(70); g.shot('/tmp/jpb/L%s_%02db.png'%(t,n))
    for k in range(4): g.press('A'); g.run(60)
    g.run(100)
