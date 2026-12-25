import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/sv5')
from boot import *
import numpy as np
states=[(f'{JJP_ROOT}/work/journey_jp.gba',s) for s in [f'{JJP_SCR}/v104/bt.ss',f'{JJP_SCR}/v104/bt_menu.ss',f'{JJP_SCR}/v104/saf.ss',f'{JJP_SCR}/v104/lor_talk.ss',f'{JJP_SCR}/sv5/j1.ss',f'{JJP_SCR}/sv5/bag_full.ss']]+[(f'{JJP_SCR}/sv5/my.gba',f'{JJP_SCR}/sv5/craft.ss'),(f'{JJP_SCR}/sv5/my.gba',f'{JJP_SCR}/sv5/tmbag.ss')]
acc=None
for rom,s in states:
    g=GBA(rom); g.load_state(s); g.run(2)
    m=np.frombuffer(g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/sv5/_ew.bin'),dtype=np.uint8)
    z=(m==0)
    acc=z if acc is None else (acc&z)
    g.close()
# runs of zero
runs=[];i=0;n=len(acc)
while i<n:
    if acc[i]:
        j=i
        while j<n and acc[j]: j+=1
        if j-i>=1024: runs.append((hex(0x2000000+i),j-i))
        i=j
    else: i+=1
print(runs)
