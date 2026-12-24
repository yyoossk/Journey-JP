from boot import *
import struct
g=boot('/home/claude/Journey-JP/work/journey_jp.gba','/tmp/sv5/j4.sav','j')
for i in range(15): g.press('B'); g.run(40)
g.run(200)
sb1=g.r32(0x30054DC); st=g.r32(0x30054E0)
print(hex(sb1),hex(st), g.r8(sb1+0x234))
open('/tmp/sv5/j4_sb1_ram.bin','wb').write(g.read(sb1,0x3DFC))
g.save_state('/tmp/sv5/j1.ss')
g.press('START'); g.run(60); g.shot('/tmp/sv5/j_m1.png')
g.close()
