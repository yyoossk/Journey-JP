import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/r19b.jp.ss')
sb1=g.r32(0x030054DC); g.w8(sb1+0x130D,g.r8(sb1+0x130D)|0x80)
p=g.r32(0x03000AD8); g.w8(p+0x63A,g.r8(p+0x63A)|2)
BM=0x02002D4C
g.w32(0x0203FF00,26); g.call(0x081E89D1,0x02036130,18,0x0203FF00); g.call(0x081EDDF1,0x02036130)
g.w16(BM,26)
g.w16(BM+0x2A,1); g.w32(0x0203FF00,1); g.call(0x081E89D1,0x02036130,10,0x0203FF00)
e=BM+0x8C
ch=None
for k in range(120):
    for m in range(4): g.w16(e+0xC+2*m,33)
    if g.r16(e+0x2E): g.w16(e+0x2A,g.r16(e+0x2E))
    g.press("a",6,20); g.run(15)
    g.shot('s/rv_%03d.png'%k)
    if g.r16(BM)!=26 and ch is None: ch=k; print('changed at',k,g.r16(BM))
    if ch is not None and k>ch+14: break
print(g.r16(BM), g.r16(BM+0x2A), g.r16(BM+0x2E), g.call(0x081EC9AD,0x02036130,18), g.call(0x081EC9AD,0x02036130,10))
pass

print('types',g.r8(BM+0x22),g.r8(BM+0x23),'pc',hex(g.pc()))
