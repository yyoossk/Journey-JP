import sys,os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_e')
from f import *
m=M('dexlist',('jp','e5'),'d3')
m.keys('A W120 R W60 R W60 R W60 R W60 R W90 .')
m.flush('size',cols=2)
m.load('dexlist')
m.keys('E W120 . A W90 . ')
m.flush('search',cols=2)
