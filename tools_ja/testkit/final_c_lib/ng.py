import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom,tag=sys.argv[1],sys.argv[2]
sav=f'{JJP_SCR}/final_c/sav/%s.sav'%tag
if os.path.exists(sav): os.remove(sav)
g=GBA(rom,sav=sav)
def A(n):
    for t in range(n):
        for i in range(5): g.press('A'); g.run(30)
A(60); g.shot(f'{JJP_SCR}/final_c/shots/ng_%s_1.png'%tag)
for k in ['R']*6: g.press(k); g.run(40)
g.shot(f'{JJP_SCR}/final_c/shots/ng_%s_2.png'%tag)
A(120); g.shot(f'{JJP_SCR}/final_c/shots/ng_%s_3.png'%tag); g.save_state(f'{JJP_SCR}/final_c/ss/ng_%s.ss'%tag)
print(tag,hex(g.r32(0x3006A18+4)))
