from boot import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/ng.sav')
prev=None
for t in range(60):
    for i in range(5): g.press('A'); g.run(30)
    sb1=g.r32(0x30054DC)
    v=g.read(sb1+0x1D10,8,tmp='/tmp/sv5/_q.bin').hex() if 0x2000000<=sb1<0x2040000 else None
    if v!=prev: print(t, hex(sb1), v); prev=v
    if t in (10,30,59): g.shot('/tmp/sv5/ng%d.png'%t)
g.save_state('/tmp/sv5/ng.ss')
g.close()
