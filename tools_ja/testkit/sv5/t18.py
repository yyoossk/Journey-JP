from boot import *
import sys
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/ng.sav'); g.load_state('/tmp/sv5/ng.ss')
for k in sys.argv[1].split(','):
    g.press(k); g.run(40)
g.shot('/tmp/sv5/ng_x.png'); g.save_state('/tmp/sv5/ng2.ss'); g.close()
