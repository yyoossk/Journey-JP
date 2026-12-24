import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,t,st=sys.argv[1],sys.argv[2],sys.argv[3]
g=GBA(rom); g.load_state(st)
g.press('A'); g.run(120); g.shot('/tmp/jpb/f%s_00.png'%t)
g.save_state('/tmp/jpb/f%s_menu.ss'%t)
seq=['right','A','wait','wait','A','wait','wait','right','A','wait','wait','A','wait','wait']
for i,k in enumerate(seq):
    if k!='wait': g.press(k)
    g.run(60); g.shot('/tmp/jpb/f%s_%02d.png'%(t,i+1))
