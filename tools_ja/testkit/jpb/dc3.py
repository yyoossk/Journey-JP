import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(f'{JJP_TK}/jpb%s_two.ss'%sys.argv[2])
# go back: we saved after 2 presses (2nd msg shown). press A to next (first msg again?) and log writes
g.watch(0x2003EB8,0x2003EBC)
for i in range(4):
    g.press('A'); g.run(90)
g.wlog(f'{JJP_SCR}/jpb/w.txt'); g.shot(f'{JJP_SCR}/jpb/w.png')
