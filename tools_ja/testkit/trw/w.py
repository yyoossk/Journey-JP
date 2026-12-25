import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); sys.path.insert(1,f'{JJP_TK}/fixw')
from charmap import enc
from emu import E
e=E(JJP_ROM); LB=0x0203F800
for s in sys.argv[1:]:
    for l in s.split('\\n'):
        e.wbytes(LB, enc(l)+b'\xff'); print(e.call(0x08275225,0,LB,0), l)
    print()
