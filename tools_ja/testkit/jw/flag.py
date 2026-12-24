import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
d={}
for st in ('/tmp/v104/saf3.ss','t/en_t.ss'):
    g=GBA('/home/claude/Journey-JP/roms/journey_v104.gba'); g.load_state(st); g.run(1)
    p=g.r32(0x30054dc); d[st]=g.read(p,0x3e00)
    g.close()
a,b=d.values()
for off in range(0xE00,0x1200):
    if a[off]!=b[off]: print(hex(off),hex(a[off]),hex(b[off]))
