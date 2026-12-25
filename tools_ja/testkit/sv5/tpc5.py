import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(f'{JJP_SCR}/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
step=20000; tot=0
while True:
    g.save_state(f'{JJP_SCR}/sv5/_c.ss')
    g.bp(0x4,step,f'{JJP_SCR}/sv5/_b.txt'); tot+=step
    if open(f'{JJP_SCR}/sv5/_b.txt').read(): break
print('chunk end',tot)
g.load_state(f'{JJP_SCR}/sv5/_c.ss')
pcs=[]
for i in range(step):
    pcs.append(g.pc()); g.bp(0x4,1,f'{JJP_SCR}/sv5/_b.txt')
    if open(f'{JJP_SCR}/sv5/_b.txt').read(): break
for p in pcs[-60:]: print(hex(p))
