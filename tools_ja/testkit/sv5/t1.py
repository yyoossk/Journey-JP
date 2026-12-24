from boot import *
g=boot('/home/claude/Journey-JP/roms/journey_v105.gba','/tmp/sv5/t_en5.sav','a')
g.shot('/tmp/sv5/a1.png')
print(hex(g.r32(0x3002798)), hex(g.r32(0x3003DF4)), hex(g.r32(0x3002794)))
g.save_state('/tmp/sv5/a1.ss')
g.close()
