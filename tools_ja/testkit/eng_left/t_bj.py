import sys, struct, os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/kit_e')
from f import *
m = M('mewtwo', ('ke',), 'bj')
m.script(b'\x25\x83\x02\x27')
m.keys('W120 . W60 . A W60 . A W60 . A W60 .')
m.flush('bj', 3)
