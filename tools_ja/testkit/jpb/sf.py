import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
for st in ['saf','saf2','saf3','saf4','bt','bt_menu','v101_bt']:
  for rom,t in (('/home/claude/Journey-JP/roms/journey.gba','a'),('/home/claude/Journey-JP/roms/journey_v104.gba','b')):
    g=GBA(rom); g.load_state('/tmp/v104/%s.ss'%st); g.run(30); g.shot('/tmp/jpb/st_%s_%s.png'%(st,t)); g.close()
