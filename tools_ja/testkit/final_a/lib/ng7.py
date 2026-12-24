import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
g=G('e4','ng4'); g.keys('U*4 L L D*4 A',30); g.run(60)
for i in range(400):
    c=g.r32(0x3006a1c)
    if c==0x81c8ddd and i>50: break
    g.pk('a',1,40)
    if i%15==14: g.pk('start',1,30)
print(i,hex(g.r32(0x3006a1c))); g.run(300); g.sh('ng7'); g.st('ng7')
