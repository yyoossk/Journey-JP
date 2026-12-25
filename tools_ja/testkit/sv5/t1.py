import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=boot(f'{JJP_ROOT}/roms/journey_v105.gba',f'{JJP_SCR}/sv5/t_en5.sav','a')
g.shot(f'{JJP_SCR}/sv5/a1.png')
print(hex(g.r32(0x3002798)), hex(g.r32(0x3003DF4)), hex(g.r32(0x3002794)))
g.save_state(f'{JJP_SCR}/sv5/a1.ss')
g.close()
