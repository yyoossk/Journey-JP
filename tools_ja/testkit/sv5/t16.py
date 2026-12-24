from boot import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/w.sav')
g.watch(0x2000000,0x2040000)
g.run(400)
for i in range(12): g.press('A'); g.run(60)
g.run(300)
g.wlog('/tmp/sv5/w3.txt')
print(hex(g.r32(0x30054DC)))
g.close()
