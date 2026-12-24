import sys,struct;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,'/tmp/v104')
from gba import GBA
import tele
ver=sys.argv[1]
if ver=='a':
    tele.ROM='/home/claude/Journey-JP/roms/journey.gba'; tele.EVP=0x2000074; tele.SBP=0x3002780; st='/tmp/v104/v101_home.ss'
else: st='/tmp/v104/v104_home.ss'
g=GBA(tele.ROM); g.load_state(st)
P=0x2005564 if ver=='a' else 0x2036130
mon=open('/tmp/v104/mon_%s.bin'%ver,'rb').read()
for slot in (1,2):
    for i,bb in enumerate(mon): g.w8(P+100*slot+i,bb)
tele.tele(g,59,0,2,4)
n=0
def shot():
    global n; g.shot('/tmp/v104/%s_q%02d.png'%(ver,n)); n+=1
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
for dep in range(2):
    g.press('A'); g.run(60); shot()
    for i in range(4): g.press('A'); g.run(60); shot()
    # party menu: choose slot (dep+1 -> pick 2nd mon each time to keep Mewtwo?) 
    g.press('DOWN'); g.run(20); g.press('A'); g.run(60); shot()
    for i in range(6): g.press('A'); g.run(60); shot()
    g.press('B'); g.run(60); g.press('B'); g.run(60)
g.save_state('/tmp/v104/%s_dep.ss'%ver)
tele.tele  # walk out: door at (4,7)
g.hold('right'); g.run(16); g.hold('right'); g.run(16); g.hold('none'); g.run(10)
for k in range(5): g.hold('down'); g.run(16); g.hold('none'); g.run(4)
g.run(200); shot()
sb=g.r32(tele.SBP); print('loc out',g.read(sb,8).hex())
g.save_state('/tmp/v104/%s_out.ss'%ver)
