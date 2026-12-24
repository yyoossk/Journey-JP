import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/r19b.jp.ss')
BM=0x02002D4C
sb1=g.r32(0x030054DC)
if sys.argv[2]=='on': g.w8(sb1+0x130D,g.r8(sb1+0x130D)|0x80)
e=BM+0x8C
g.w16(e+0x2A,1)
for m in range(4): g.w16(BM+0xC+2*m,33)
sp=g.r16(e)
for k in range(80):
    g.press('a',6,20); g.run(15)
    if g.r16(e)!=sp and g.r16(e)!=0:
        g.run(200); break
o=e
print(hex(g.r16(o)),[g.r8(o+0x22+i) for i in range(3)],[g.r16(o+0xC+2*i) for i in range(4)])
MI=None
