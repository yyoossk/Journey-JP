import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba',sav=f'{JJP_SCR}/sv5/w.sav')
g.watch(0x2000000,0x2040000)
g.run(400)
for i in range(12): g.press('A'); g.run(60)
g.run(300)
g.wlog(f'{JJP_SCR}/sv5/w3.txt')
print(hex(g.r32(0x30054DC)))
g.close()
