import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']=sys.argv[1]
from f import *
m=M('se0',('jp',) if len(sys.argv)>3 else ('jp','e5'),sys.argv[2]); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
m.keys('D W40 . D W40 . A W60 . R W40 . B W60 . D W40 .')
