import sys,struct;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,'/tmp/v104')
from gba import GBA
import tele
rom=sys.argv[1]; tag=sys.argv[2]; two=sys.argv[3]=='2'; egg=len(sys.argv)>4
tele.ROM=rom; tele.EVP=0x2000074; tele.SBP=0x3002780; home='/tmp/v104/v101_home.ss'
import os
_r=GBA.read
GBA.read=lambda self,a,n: _r(self,a,n,tmp='/tmp/jpb/_d%d.bin'%os.getpid())
g=GBA(rom); g.load_state('/tmp/v104/a_dep.ss'); s=g.r32(tele.SBP); reg=g.read(s+0x3000,0x150)
g.load_state(home); s=g.r32(tele.SBP)
for i,b in enumerate(reg): g.w8(s+0x3000+i,b)
if two:
    mon=reg[0x24:0x24+80]
    for i,b in enumerate(mon): g.w8(s+0x30B0+i,b)
if egg:
    g.w32(s+0x313C,0x12345678); g.w8(s+0x12BC, g.r8(s+0x12BC)|0x40)
    P=0x2005564
    for i in range(100): g.w8(P+500+i,0)
tele.tele(g,37,34,40,29)
g.hold('up'); g.run(6); g.hold('none'); g.run(20)
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
for i in range(int(os.environ.get("N","16"))):
    g.shot('/tmp/jpb/%s%d%s_%02d.png'%(tag,two,'e' if egg else '',i)); g.press('A'); g.run(90)
