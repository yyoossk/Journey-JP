import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1])
for i,s in enumerate(sys.argv[2:]):
    g.load_state(s); g.run(30); g.shot(f'{JJP_SCR}/colon/s/peek%d.png'%i)
    sb=struct.unpack('<I',g.read(0x3002780,4))[0]
    print(i,s,hex(sb), g.read(sb+4,2).hex() if 0x2000000<sb<0x2040000 else '-')
