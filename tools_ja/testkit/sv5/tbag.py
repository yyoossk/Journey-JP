from boot import *
from lib4 import *
import heap,sys
ROM=sys.argv[1] if len(sys.argv)>1 else '/tmp/sv5/my.gba'
NI,NT=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (220,226)
g=GBA(ROM,sav='/tmp/sv5/bag.sav'); g.load_state('/tmp/sv5/base5.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1A90,0x1E00,4): g.w32(sb1+o,0)
for o in range(0x36A0,0x3930,4): g.w32(sb1+o,0)
for i in range(7): g.w8(sb1+0x1D12+i,0xFF)
def openbag(first=False):
    g.press('START'); g.run(60)
    if first: g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20)
    g.press('A'); g.run(120)
def closebag():
    g.press('B'); g.run(90); g.press('B'); g.run(60)
openbag(True); g.shot('/tmp/sv5/bz.png'); closebag()
sb1=g.r32(SB1P)
print('magic', hex(g.r32(sb1+0x1A90)), hex(g.r32(sb1+0x36A0)), g.read(sb1+0x1D10,12,tmp='/tmp/sv5/_q.bin').hex())
for i in range(NI): setslot(g,'items',i,1+i%200,1+i)
for i in range(NT): setslot(g,'tm',i,1+i,1+i)
openbag()
g.shot('/tmp/sv5/b0.png')
g.hold('UP'); g.run(8); g.hold('none'); g.run(30)   # 上でいちばん下へ回る
g.shot('/tmp/sv5/b1.png')
g.press('RIGHT'); g.run(60); g.press('RIGHT'); g.run(60); g.press('RIGHT'); g.run(60)
g.shot('/tmp/sv5/b2.png')
g.press('UP'); g.run(40); g.shot('/tmp/sv5/b3.png')
g.press('UP'); g.run(40); g.shot('/tmp/sv5/b4.png')
bad=[b for b in heap.walk(g) if not b[3]]
print('heap ok' if not bad else ('HEAP BAD',bad))
for b in heap.walk(g): print(hex(b[0]),b[1],hex(b[2]))
g.save_state('/tmp/sv5/bagtest.ss')
g.close()
