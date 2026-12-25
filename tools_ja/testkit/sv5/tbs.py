import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav',exe=f'{JJP_TK}/sv5/h/gbah'); g.load_state(f'{JJP_SCR}/sv5/n6.ss'); g.run(5); g.cmd('until','81c8ddc',5000000)
for c in sys.argv[1:]:
    parts=c.split(':'); f=parts[0]; args=[int(x,0) for x in parts[1:]]
    print(f, g.call(S[f] if f in S else int(f,16), *args))
print(g.cmd('trap', 20000000, f'{JJP_SCR}/sv5/trap.txt'))
