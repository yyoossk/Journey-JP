import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']='/tmp/trofix.gba'
from f import *
m=M('se0',('jp','e5'),'trw_se2'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
# 下へ：なまえ・とくせい・せいかく、左右で 値を かえる
for k in 'D D R R L D R L L D'.split():
    m.keys(k+' W40 .')
# A で へんこう（のうりょく・どりょく・こたい・めざパ）
for k in 'A W60 . R W40 . R W40 . D W30 . D W30 . Rb W40 . Rb W40 . Rb W40 . B W60 . Lb W40 . Lb W40 .'.split(' '): m.keys(k)
m.flush('trw_se2',2)
