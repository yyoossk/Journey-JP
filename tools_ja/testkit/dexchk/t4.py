import sys,os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_e')
from f import *
m=M('dexlist',('jp','e5'),'d4')
m.keys('E W120 A W60 D D D D D W30 . A W2 .')
m.keys('W6 . W10 . W20 . W60 .')
m.flush('searching',cols=2)
