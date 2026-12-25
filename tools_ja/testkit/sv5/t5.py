import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct
g=boot(f'{JJP_ROOT}/work/journey_jp.gba',f'{JJP_SCR}/sv5/j4.sav','j')
for i in range(15): g.press('B'); g.run(40)
g.run(200)
sb1=g.r32(0x30054DC); st=g.r32(0x30054E0)
print(hex(sb1),hex(st), g.r8(sb1+0x234))
open(f'{JJP_SCR}/sv5/j4_sb1_ram.bin','wb').write(g.read(sb1,0x3DFC))
g.save_state(f'{JJP_SCR}/sv5/j1.ss')
g.press('START'); g.run(60); g.shot(f'{JJP_SCR}/sv5/j_m1.png')
g.close()
