import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,t=sys.argv[1],sys.argv[2]
g=GBA(rom); g.load_state('/tmp/v104/v101_bt.ss'); g.run(30)
g.press('right'); g.run(20); g.press('A')
for i in range(8):
    g.run(60)
    if i==3: g.press('A')
g.save_state('/tmp/jpb/bt%s_m.ss'%t)
seq=['left','right','A','wait','wait','A','wait','wait','down','up','right','A','wait','wait','A','wait','wait']
for i,k in enumerate(seq):
    if k!='wait': g.press(k)
    g.run(60); g.shot('/tmp/jpb/c%s_%02d.png'%(t,i))
