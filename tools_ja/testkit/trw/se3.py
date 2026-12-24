import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']='/tmp/trofix.gba'
from f import *
m=M('se0',('jp','e5'),'trw_se3'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
m.keys('D W40 . D W40 . D W40 . D W40 . U W40 . U W40 .')
m.keys('A W60 . R W40 . R W40 . R W40 . L W40 . B W60 .')
m.keys('D W40 A W60 . R W40 . B W60 .')
m.keys('U W40 U W40 U W40 U W40 U W40 U W40 . A W60 . D W40 . R W40 . Rb W40 . Rb W40 . Rb W40 . Rb W40 . B W60 .')
m.flush('trw_se3',2)
