import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey.gba'); g.load_state(f'{JJP_SCR}/jpb/a_two.ss')
for i in range(3):
    g.press('A'); g.run(90)
g.shot(f'{JJP_SCR}/jpb/w2a.png')
g.watch(0x2020000,0x2040000)
g.press('A'); g.run(30)
g.wlog(f'{JJP_SCR}/jpb/w2.txt'); g.shot(f'{JJP_SCR}/jpb/w2b.png')
