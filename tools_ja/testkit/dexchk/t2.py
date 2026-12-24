import sys,os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_e')
from f import *
m=M('home2',('jp','e5'),'d2')
m.keys('B W30 B W30 S W30 A W150 .')
m.save('dexlist')
m.keys('A W120 . R W60 . R W60 . R W60 . R W60 .')
m.flush('info',cols=2)
m.load('dexlist')
m.keys('S W90 . E W90 .')
m.flush('list',cols=2)
