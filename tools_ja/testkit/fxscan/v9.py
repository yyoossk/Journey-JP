import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_SCR}/fx2.gba')
g.load_state(f'{JJP_SCR}/fxscan/menu.ss')
m=g.read(0x02010000,0x8000)
i=m.find(bytes.fromhex('04006eac'))
print(hex(0x02010000+i))
# print regions of nonzero-key pattern: list runs of '0000 64ac'
o=0
while o<len(m)-4:
    if m[o:o+4]==bytes.fromhex('000064ac'):
        st=o
        while m[o:o+4]==bytes.fromhex('000064ac'): o+=4
        print('empty run',hex(0x02010000+st),hex(0x02010000+o),(o-st)//4)
    else: o+=4
g.close()
