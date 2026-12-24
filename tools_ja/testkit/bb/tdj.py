import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/r19b.jp.ss')
BM=0x02002D4C; sb1=g.r32(0x030054DC); D=0x0203C058
orig=g.read(BM,0x8C)
for flag in (0,1):
  for dojo in ('none','camo','other','vs0'):
    for i,b in enumerate(orig): pass
    g.w8(BM+0x22,15); g.w8(BM+0x23,15)
    v=g.r8(sb1+0x130D); g.w8(sb1+0x130D,(v|0x80) if flag else v&0x7f)
    if dojo=='none': g.w16(D,0)
    else:
        g.w16(D,0x5356); g.w8(D+3,0 if dojo=='vs0' else 1); g.w8(D+2,3 if dojo=='camo' else 2)
    sp=g.call(0x08240BBD,BM)
    print('flag',flag,dojo,'types',g.r8(BM+0x22),g.r8(BM+0x23),'call',sp)
