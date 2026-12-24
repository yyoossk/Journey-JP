import sys,struct;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,'/tmp/v104')
from gba import GBA
import tele
ver=sys.argv[1]
if ver=='a':
    tele.ROM='/home/claude/Journey-JP/roms/journey.gba'; tele.EVP=0x2000074; tele.SBP=0x3002780; st='/tmp/v104/v101_home.ss'
else: st='/tmp/v104/v104_home.ss'
g=GBA(tele.ROM); g.load_state(st)
tele.tele(g,37,34,40,29)
g.hold('up'); g.run(6); g.hold('none'); g.run(20)
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
g.shot('/tmp/v104/%s_d0.png'%ver); g.save_state('/tmp/v104/%s_dc.ss'%ver)
for i in range(8):
    g.press('A'); g.run(60); g.shot('/tmp/v104/%s_d%d.png'%(ver,i+1))
