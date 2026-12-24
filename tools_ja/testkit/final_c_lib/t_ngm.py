import sys,os; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from f import V,SH,SS,sheet
t=sys.argv[1]
sav='/tmp/final_c/sav/ngm_%s.sav'%t
if os.path.exists(sav): os.remove(sav)
g=GBA(V[t]['rom'],sav=sav)
fs=[]
g.run(600)
for i in range(40):
    g.press('a',8,20); g.run(50)
    f='%s/ngm_%s_%02d.png'%(SH,t,i); g.shot(f); fs.append(f)
g.save_state('%s/ngm0_%s.ss'%(SS,t))
sheet([[f] for f in fs],SH+'/ngm_%s.png'%t,cols=8)
