import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom, st, out = sys.argv[1], sys.argv[2], sys.argv[3]
seq = sys.argv[4].split() if len(sys.argv) > 4 else []
g = GBA(rom); g.load_state(st); g.run(30)
for k in seq:
    if k.startswith('W'): g.run(int(k[1:]))
    else: g.press(k, 6, 20); g.run(30)
g.shot(out)
print(hex(g.pc()))
g.close()
