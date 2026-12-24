import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,t,st=sys.argv[1],sys.argv[2],sys.argv[3]
g=GBA(rom); g.load_state(st)
seq=['down','right','up','left','right','down','left','up','down','right','up','A','wait','wait']
for i,k in enumerate(seq):
    if k!='wait': g.press(k)
    g.run(40); g.shot('/tmp/jpb/n%s_%02d.png'%(t,i))
