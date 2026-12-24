import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,t=sys.argv[1],sys.argv[2]
g=GBA(rom); g.load_state('/tmp/v104/v101_bt.ss'); g.run(30)
g.shot('/tmp/jpb/bt%s_0.png'%t)
g.press('right'); g.run(20); g.shot('/tmp/jpb/bt%s_1.png'%t)
g.press('A'); 
for i in range(2,10):
    g.run(60); g.shot('/tmp/jpb/bt%s_%d.png'%(t,i))
    if i==5: g.press('A')
