import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/r19b.jp.ss')
print('flags',hex(g.r32(0x02002924)))
BM=0x02002D4C
for b in range(4):
    o=BM+0x8C*b
    print(b,hex(g.r16(o)),'hp',g.r16(o+0x2A),g.r16(o+0x2E),'ab',g.r16(o+0x20))
EP=0x02036388
for i in range(6):
    print('enemy',i,g.call(0x081EC9AD,EP+100*i,11), g.call(0x081EC9AD,EP+100*i,57))
g.shot('s/t0.png')
