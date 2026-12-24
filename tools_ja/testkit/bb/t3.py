import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/r19b.jp.ss')
BM=0x02002D4C
sb1=g.r32(0x030054DC)
print('flagbyte',hex(g.r8(sb1+0x130D)))
def ty(b): o=BM+0x8C*b; return [g.r8(o+0x22+i) for i in range(3)], [g.r16(o+0xC+2*i) for i in range(4)]
print('before',ty(0),ty(1))
g.call(0x08240BBD,BM); print('flag off call',ty(0))
g.w8(sb1+0x130D,g.r8(sb1+0x130D)|0x80)
g.call(0x08240BBD,BM); g.call(0x08240BBD,BM+0x8C); print('flag on call',ty(0),ty(1))
