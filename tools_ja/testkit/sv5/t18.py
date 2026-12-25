import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba',sav=f'{JJP_SCR}/sv5/ng.sav'); g.load_state(f'{JJP_SCR}/sv5/ng.ss')
for k in sys.argv[1].split(','):
    g.press(k); g.run(40)
g.shot(f'{JJP_SCR}/sv5/ng_x.png'); g.save_state(f'{JJP_SCR}/sv5/ng2.ss'); g.close()
