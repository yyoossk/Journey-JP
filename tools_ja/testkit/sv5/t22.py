from boot import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/ng.sav'); g.load_state('/tmp/sv5/ngt0.ss')
g.watch(0x2015C60,0x2015C70)
for t in range(8):
    for i in range(5): g.press('A'); g.run(30)
g.wlog('/tmp/sv5/w4.txt'); g.close()
