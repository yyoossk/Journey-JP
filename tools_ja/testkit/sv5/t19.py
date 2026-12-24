from boot import *
import sys
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/ng.sav'); g.load_state(sys.argv[1])
for k in sys.argv[2].split(','):
    if k: g.press(k); g.run(30)
g.shot('/tmp/sv5/ngl.png')
prev=None
for t in range(int(sys.argv[4])):
    for i in range(5): g.press('A'); g.run(30)
    sb1=g.r32(0x30054DC)
    v=g.read(sb1+0x1D10,8,tmp='/tmp/sv5/_q.bin').hex() if 0x2000000<=sb1<0x2040000 else None
    if v!=prev: print(t, hex(sb1), v); prev=v; g.save_state('/tmp/sv5/ngt%d.ss'%t)
g.shot('/tmp/sv5/ngend.png')
g.save_state(sys.argv[3])
g.close()
