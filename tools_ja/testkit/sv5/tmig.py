from boot import *
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/sv5/m5.sav')
g.watch(0x202D900,0x2038400)
g.run(400)
for i in range(12): g.press('A'); g.run(60)
g.run(200)
g.wlog('/tmp/sv5/wm.txt')
print(hex(g.r32(0x3003DF4)))
