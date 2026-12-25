import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
# python3 seq.py rom state prefix  key... ; 'sN' = screenshot name N, 'wN' wait
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
pre=sys.argv[3]
for k in sys.argv[4:]:
    if k.startswith('w'): g.run(int(k[1:])); continue
    if k.startswith('s:'): g.shot(pre+k[2:]+'.png'); continue
    if k.startswith('ss:'): g.save_state(pre+k[3:]+'.ss'); continue
    g.press(k,6,20); g.run(40)
