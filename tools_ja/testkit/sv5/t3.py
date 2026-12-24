from boot import *
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/sv5/t_en5.sav'); g.load_state('/tmp/sv5/a1.ss')
for i in range(15): g.press('B'); g.run(40)
g.run(200)
g.save_state('/tmp/sv5/a2.ss')
g.press('START'); g.run(60); g.shot('/tmp/sv5/m1.png')
g.close()
