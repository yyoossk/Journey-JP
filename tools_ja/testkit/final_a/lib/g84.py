import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
g=G('jp','pre12')
pcs=[]
for i in range(4000):
    pcs.append((g.pc(),int(g.cmd('reg',14),16),int(g.cmd('reg',13),16)))
    g.bp(0,1,'/dev/null')
bad=next(i for i,p in enumerate(pcs) if (p[2]>>24)!=3)
print('sp bad at',bad)
for p in pcs[max(0,bad-80):bad+3]: print('%08X lr %08X sp %08X'%p)
