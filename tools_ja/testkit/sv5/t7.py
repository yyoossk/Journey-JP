import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=boot(f'{JJP_ROOT}/roms/journey_v105.gba',f'{JJP_SCR}/sv5/e5m.sav','e')
for i in range(15): g.press('B'); g.run(40)
g.run(200)
print(hex(g.r32(0x3002798)),hex(g.r32(0x3003DF4)),hex(g.r32(0x3002794)))
open(f'{JJP_SCR}/sv5/e5_st_ram.bin','wb').write(g.read(g.r32(0x3003DF4),0xA9D0))
open(f'{JJP_SCR}/sv5/e5_sb1_ram.bin','wb').write(g.read(g.r32(0x3002798),0x3E00))
open(f'{JJP_SCR}/sv5/e5_sb2_ram.bin','wb').write(g.read(g.r32(0x3002794),0xF80))
g.save_state(f'{JJP_SCR}/sv5/e5.ss')
g.close()
