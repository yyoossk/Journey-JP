import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=boot(f'{JJP_ROOT}/roms/journey_v104.gba',f'{JJP_SCR}/sv5/t_en4.sav','b')
st=g.r32(0x30054E0); print(hex(st), hex(g.r32(0x30054DC)))
open(f'{JJP_SCR}/sv5/st4.bin','wb').write(g.read(st,0x8560))
g.save_state(f'{JJP_SCR}/sv5/b1.ss')
g.close()
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/sv5/t_en5.sav'); g.load_state(f'{JJP_SCR}/sv5/a1.ss'); g.run(1)
open(f'{JJP_SCR}/sv5/st5.bin','wb').write(g.read(0x202d968,0xA9D0))
g.close()
