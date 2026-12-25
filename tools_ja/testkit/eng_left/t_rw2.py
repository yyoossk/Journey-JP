import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
st=sys.argv[1]; keys=sys.argv[2]
open(f'{JJP_SCR}/engl/rw.txt','w').write('0923DF40 0923E0A0\n086FF1A0 086FF1D8\n09245A00 09245A60\n')
g=GBA(JJP_ROM); g.load_state(st); g.run(10)
g.rwatch(f'{JJP_SCR}/engl/rw.txt')
for k in keys.split():
    if k.startswith('w'): g.run(int(k[1:]))
    else: g.press(k); g.run(10)
n=g.rlog(f'{JJP_SCR}/engl/rlog.txt'); print('reads',n)
g.shot(sys.argv[3]); g.close()
