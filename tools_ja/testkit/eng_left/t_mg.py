import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(JJP_ROM); g.load_state(f'{JJP_SCR}/fdx/ss/bag0_jp.ss'); g.run(10)
g.w32(0x3006a1c, int(sys.argv[1],16)); g.run(200); g.shot(f'{JJP_SCR}/engl/mg_a.png')
g.press('a'); g.run(120); g.shot(f'{JJP_SCR}/engl/mg_b.png'); g.close()
