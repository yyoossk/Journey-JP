import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']=f'{JJP_SCR}/trofix.gba'
from f import *
m=M('se0',('jp','e5'),'trw_se2'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
# 下へ：なまえ・とくせい・せいかく、左右で 値を かえる
for k in 'D D R R L D R L L D'.split():
    m.keys(k+' W40 .')
# A で へんこう（のうりょく・どりょく・こたい・めざパ）
for k in 'A W60 . R W40 . R W40 . D W30 . D W30 . Rb W40 . Rb W40 . Rb W40 . B W60 . Lb W40 . Lb W40 .'.split(' '): m.keys(k)
m.flush('trw_se2',2)
