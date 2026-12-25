import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from gba import GBA
import charmap
g=GBA(f'{JJP_SCR}/battle.gba'); g.load_state(f'{JJP_SCR}/bb/editor.ss')
def W(font,s,jp=True):
    b=charmap.enc(s,jp)+b'\xff'
    for i,x in enumerate(b): g.w8(0x0203FE00+i,x)
    return int(g.call(0x08275225,font,0x0203FE00,0).split()[0],16)
for s in ['Stat','EVs','IVs','EVs(L)']: print('en',s,W(0xC,s,False))
for s in ['のうりょく','ステータス','どりょくち','こたいち','どりょく','こたい','じつすうち','ちから','どりょく(L)','どりょくち(L)']: print(s,W(0xC,s))
for s in ['Nature','せいかく','とくせい']: print('B',s,W(0xB,s, s.isascii()==False))
for s in ['Party','Box','てもち','ボックス','Save','けってい','セーブ']: print('7',s,W(7,s, not s.isascii()))
for s in ['ステ','のうりょく','めざパ タイプ','めざめるパワー','せいかく','HP Type']: print('hdr7',s,W(7,s, not s.isascii()))
print('----')
for f in (7,0xC,0xB,1,0,8):
    print(f,[ (s,W(f,s)) for s in ['じっすう','どりょく','こたい','どりょく(L)','どりょくL','こたいち','どりょくち','のうりょく','ステータス']])
