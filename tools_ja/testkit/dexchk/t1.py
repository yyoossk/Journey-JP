import sys,os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_e')
from f import *
m=M(sys.argv[1],('jp','e5'),'dex')
m.keys('B W30 B W30 S W30 .')
m.flush('menu_'+sys.argv[1],cols=2)
