import sys,struct;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,'/tmp/v104')
from gba import GBA
import tele
ver=sys.argv[1]
if ver=='a': tele.ROM='/home/claude/Journey-JP/roms/journey.gba'; tele.SBP=0x3002780
g=GBA(tele.ROM); g.load_state('/tmp/v104/%s_dep.ss'%ver)
def step(k,n=1):
    for _ in range(n): g.hold(k); g.run(16); g.hold('none'); g.run(30)
step('down',2); step('right',2); step('down',2); g.run(200)
step('right',5); g.hold('up'); g.run(5); g.hold('none'); g.run(20)
sb=g.r32(tele.SBP); print('loc',g.read(sb,8).hex())
for i in range(8):
    g.shot('/tmp/v104/%s_m%d.png'%(ver,i)); g.press('A'); g.run(70)
