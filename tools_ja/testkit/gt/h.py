import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
SB1=0x030054DC; SB2=0x030054D8
def sb1(g): return struct.unpack('<I',g.read(SB1,4))[0]
def sb2(g): return struct.unpack('<I',g.read(SB2,4))[0]
def pos(g):
    d=g.read(0x2003200,0x24*20)
    for o in range(0x78,len(d)-0x24,0x24):
        if d[o]&1 and d[o+8]==0xff: return struct.unpack_from('<hh',d,o+0x10)
    return (0,0)
def info(g):
    s=sb1(g); b=g.read(s,8)
    return dict(xy=struct.unpack_from('<hh',b,0), map=(b[4],b[5]), pos=pos(g))
