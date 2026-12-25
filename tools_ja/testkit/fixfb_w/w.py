import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixw')
from emu import E, BUF
from charmap import enc
e=E(f'{JJP_SCR}/fixfb.gba')
def W(s,f=2):
    e.wbytes(BUF,enc(s)+b'\xff'); return e.call(0x08275225,f,BUF,0)
for s in sys.argv[1:]:
    print(repr(s),[W(s,f) for f in (0,1,2)])
