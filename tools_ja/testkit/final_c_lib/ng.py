import sys,os; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,tag=sys.argv[1],sys.argv[2]
sav='/tmp/final_c/sav/%s.sav'%tag
if os.path.exists(sav): os.remove(sav)
g=GBA(rom,sav=sav)
def A(n):
    for t in range(n):
        for i in range(5): g.press('A'); g.run(30)
A(60); g.shot('/tmp/final_c/shots/ng_%s_1.png'%tag)
for k in ['R']*6: g.press(k); g.run(40)
g.shot('/tmp/final_c/shots/ng_%s_2.png'%tag)
A(120); g.shot('/tmp/final_c/shots/ng_%s_3.png'%tag); g.save_state('/tmp/final_c/ss/ng_%s.ss'%tag)
print(tag,hex(g.r32(0x3006A18+4)))
