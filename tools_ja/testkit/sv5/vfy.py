import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
def raw(g,b,p):
    ptr=int(g.call(S['GetBoxedMonPtr'],b,p).split()[0],16); return g.read(ptr,80,tmp=f'{JJP_SCR}/sv5/_x.bin')
import shutil; shutil.copy(f'{JJP_SCR}/sv5/tb.sav',f'{JJP_SCR}/sv5/tbx.sav'); g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tbx.sav'); g.load_state(f'{JJP_SCR}/sv5/tb_loaded.ss'); g.run(2)
before=raw(g,0,0); g.close()
import shutil
g=boot(f'{JJP_SCR}/sv5/full.gba',f'{JJP_SCR}/sv5/tb.sav','z')
for i in range(15): g.press('B'); g.run(40)
print('count', [int(g.call(S['CountMonsInBox'],b).split()[0],16) for b in range(22)])
print('moved same', raw(g,18,1)==before, 'src empty', raw(g,0,0)[0x13]&2==0)
print('cur', g.r8(g.r32(0x30054E0)))
