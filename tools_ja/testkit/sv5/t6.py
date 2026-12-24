from boot import *
import struct
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/j4.sav'); g.load_state('/tmp/sv5/j1.ss')
sb1=0x2013f88; st=0x200b9a8
party=g.read(sb1+0x238,600)
slots=[(0,0),(0,1),(0,2),(1,5),(7,10),(13,29),(13,0)]
for k,(b,i) in enumerate(slots):
    m=party[100*(k%6):100*(k%6)+80]
    a=st+4+(b*30+i)*80
    for j in range(0,80,4): g.w32(a+j,struct.unpack_from('<I',m,j)[0])
g.w8(st,13)  # current box
g.w8(st+0x83C2+3,5)  # wallpaper box 3
g.press('START'); g.run(60)
g.press('UP'); g.run(20); g.press('UP'); g.run(20)
g.press('A'); g.run(90); g.shot('/tmp/sv5/j_m3.png')
g.press('A'); g.run(400); g.shot('/tmp/sv5/j_m4.png')
g.press('A'); g.run(400)
g.press('B'); g.run(60)
open('/tmp/sv5/j4_st_ram.bin','wb').write(g.read(st,0x8560))
g.close()
