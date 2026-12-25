import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from f import *
import json
N=json.load(open(f'{JJP_SCR}/final_d/items.json'))
m=M('craft2a',('jp',),'bagram2')
t='jp'; s1=m.sb1(t); d=m.rd(t,s1,0x1000)
key=struct.unpack_from('<H',d,0x576)[0]^5
print('key',hex(key))
prev=None
for o in range(0x300,0xC00,4):
    it,q=struct.unpack_from('<HH',d,o); qq=q^key
    if it and it<1100 and qq<1000: print(hex(o),it,qq,N.get(str(it),['?'])[0])
