from boot import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/ng.sav'); g.load_state('/tmp/sv5/ng5.ss')
for i in range(40):
    try:
        g.press('A'); g.run(30)
    except Exception as e:
        print('died at',i,e); break
    if i%5==0: g.shot('/tmp/sv5/c%d.png'%i); g.save_state('/tmp/sv5/c%d.ss'%i)
