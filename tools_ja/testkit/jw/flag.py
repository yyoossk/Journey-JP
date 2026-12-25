import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
d={}
for st in (f'{JJP_SCR}/v104/saf3.ss','t/en_t.ss'):
    g=GBA(f'{JJP_ROOT}/roms/journey_v104.gba'); g.load_state(st); g.run(1)
    p=g.r32(0x30054dc); d[st]=g.read(p,0x3e00)
    g.close()
a,b=d.values()
for off in range(0xE00,0x1200):
    if a[off]!=b[off]: print(hex(off),hex(a[off]),hex(b[off]))
