import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_SCR}/fx2.gba')
g.load_state(f'{JJP_SCR}/fxscan/menu.ss')
ew=g.read(0x02000000,0x40000)
sb1=g.r32(0x3005008); print('sb1',hex(sb1))
for o in range(0,len(ew)-16,2):
    if struct.unpack_from("<H",ew,o)[0]==4 and ew[o+2:o+4]!=bytes(2) and ew[o+4:o+12]==bytes(8):
        print(hex(0x02000000+o), ew[o-8:o+12].hex())
g.close()
