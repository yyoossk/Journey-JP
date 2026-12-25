import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v104.gba')
T=f'{JJP_SCR}/play104_b/_d.bin'
def iw(st):
    g.load_state(st); g.run(1); return g.read(0x3000000,0x8000,tmp=T)
a=iw(f'{JJP_SCR}/v104/v104_home.ss'); b=iw(f'{JJP_SCR}/v104/bt.ss'); c=iw(f'{JJP_SCR}/v104/saf.ss')
for o in range(0,0x8000,4):
    x,y,z=[struct.unpack_from('<I',d,o)[0] for d in (a,b,c)]
    if all(0x8000000<v<0xA000000 and v&1 for v in (x,y)) and x!=y and x==z:
        print(hex(0x3000000+o),hex(x),hex(y),hex(z))
