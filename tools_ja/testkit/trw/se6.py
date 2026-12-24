import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']='/tmp/trofix.gba'
from f import *
m=M('se0',('jp','e5'),'trw_se6'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
for k in 'D D D D D D D R R L A B Rb W40 Lb'.split():
    if k.startswith('W'): m.run(int(k[1:])); continue
    m.keys(k+' W40 .')
m.flush('trw_se6',4)
