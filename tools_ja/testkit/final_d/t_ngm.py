import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from f import V,SH,SS,sheet
t=sys.argv[1]
sav=f'{JJP_SCR}/final_d/sav/ngm_%s.sav'%t
if os.path.exists(sav): os.remove(sav)
g=GBA(V[t]['rom'],sav=sav)
fs=[]
g.run(600)
for i in range(40):
    g.press('a',8,20); g.run(50)
    f='%s/ngm_%s_%02d.png'%(SH,t,i); g.shot(f); fs.append(f)
g.save_state('%s/ngm0_%s.ss'%(SS,t))
sheet([[f] for f in fs],SH+'/ngm_%s.png'%t,cols=8)
