import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/sv5')
from boot import *
import numpy as np
states=[(f'{JJP_ROOT}/work/journey_jp.gba',s) for s in [f'{JJP_SCR}/v104/bt.ss',f'{JJP_SCR}/v104/saf.ss',f'{JJP_SCR}/sv5/j1.ss']]+[(f'{JJP_SCR}/sv5/my.gba',f'{JJP_SCR}/sv5/craft.ss'),(f'{JJP_SCR}/sv5/my.gba',f'{JJP_SCR}/sv5/tmbag.ss')]
acc=None
for rom,s in states:
    g=GBA(rom); g.load_state(s); g.run(2)
    m=np.frombuffer(g.read(0x203CD00,0x3300,tmp=f'{JJP_SCR}/sv5/_ew.bin'),dtype=np.uint8)
    nz=m!=0
    acc=nz if acc is None else (acc|nz)
    g.close()
idx=np.nonzero(acc)[0]
# ranges
r=[];s=idx[0];p=s
for i in idx[1:]:
    if i>p+16: r.append((hex(0x203CD00+s),hex(0x203CD00+p+1))); s=i
    p=i
r.append((hex(0x203CD00+s),hex(0x203CD00+p+1)))
print(r)
