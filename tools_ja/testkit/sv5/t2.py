from boot import *
g=boot('/home/claude/Journey-JP/roms/journey_v104.gba','/tmp/sv5/t_en4.sav','b')
st=g.r32(0x30054E0); print(hex(st), hex(g.r32(0x30054DC)))
open('/tmp/sv5/st4.bin','wb').write(g.read(st,0x8560))
g.save_state('/tmp/sv5/b1.ss')
g.close()
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/sv5/t_en5.sav'); g.load_state('/tmp/sv5/a1.ss'); g.run(1)
open('/tmp/sv5/st5.bin','wb').write(g.read(0x202d968,0xA9D0))
g.close()
