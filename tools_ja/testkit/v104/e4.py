import sys,struct;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,'/tmp/v104')
from gba import GBA
import tele
ver=sys.argv[1]
if ver=='a':
    tele.ROM='/home/claude/Journey-JP/roms/journey.gba'; tele.EVP=0x2000074; tele.SBP=0x3002780; st='/tmp/v104/v101_home.ss'
else:
    st='/tmp/v104/v104_home.ss'
g=GBA(tele.ROM); g.load_state(st)
ew=g.read(0x2000000,0x40000)
c=[o for o in range(0,0x40000-600,4) if all(ew[o+100*i+0x54]==100 for i in range(6)) and all(ew[o+100*i+0x58]>0 for i in range(6))]
print('party cands',[hex(0x2000000+o) for o in c])
tele.tele(g,47,0,4,5)
g.shot('/tmp/v104/%s_e0.png'%ver)
for k in range(4):
    g.hold('up'); g.run(16); g.hold('none'); g.run(4)
g.run(300); g.shot('/tmp/v104/%s_e1.png'%ver)
sb=g.r32(tele.SBP); print('loc after up',g.read(sb,8).hex())
g.save_state('/tmp/v104/%s_e4door.ss'%ver)
P=0x2000000+c[-1]
g.w16(P+0x56,1)
for i in range(1,6): g.w16(P+100*i+0x56,0)
for k in range(8):
    g.hold('up'); g.run(16); g.hold('none'); g.run(4)
g.shot('/tmp/v104/%s_e2.png'%ver)
g.press('A'); g.run(60)
for i in range(150):
    g.press('A',4,20); g.run(10)
for i in range(80):
    g.run(60)
    if i%8==0: g.shot('/tmp/v104/%s_l%02d.png'%(ver,i))
    if i%10==9: g.press('A')
sb=g.r32(tele.SBP); print('loc end',g.read(sb,8).hex())
