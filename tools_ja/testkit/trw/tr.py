import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']='/tmp/trofix.gba'
from f import *
m=M('ft0',('jp',),'trw_ta'); reenter(m)
m.keys('S W60 D W30 D W30 D W30 D W30 D W30 A W150 .')
for i in range(1,47):
    m.keys('D W25 .')
