import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/bb/party_sub.ss')
for i in range(4): g.press('down',6,14); g.run(6)
g.press('a',6,10)
print(g.bp(0x81B0400, 20000000, f'{JJP_SCR}/bb/bp1.txt'))
g.run(60)
g.press('right',6,20); g.run(30)
g.press('a',6,2)
print(g.bp(0x81B0400, 6000000, f'{JJP_SCR}/bb/bp2.txt'))
