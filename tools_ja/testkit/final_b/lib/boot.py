import sys,time; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom=sys.argv[1]; tag=sys.argv[2]
g=GBA(rom); t=time.time()
g.run(600); g.shot('/tmp/final_b/s/%s_boot0.png'%tag)
for i in range(40):
    g.press('a',6,20); g.run(60)
    if i%4==0: g.shot('/tmp/final_b/s/%s_boot%02d.png'%(tag,i))
g.save_state('/tmp/final_b/%s_b1.ss'%tag)
print(time.time()-t)
