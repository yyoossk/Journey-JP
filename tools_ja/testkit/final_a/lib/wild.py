import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,random; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from j import *
from fa import big
st,name=sys.argv[1],sys.argv[2]
j=J(f'{JJP_SCR}/final_a/ss/%s.jp.ss'%st)
w,h,M=j.layout(); 
random.seed(1)
for i in range(400):
    if j.g.r32(CB2)==0x808e799 or (j.g.r32(CB2)!=CB2_OW): break
    j.step(random.choice(['up','down','left','right']))
print('cb2',hex(j.g.r32(CB2)),i,j.pos())
fs=[]
for k in range(60):
    j.g.run(20); fs.append(j.shot('%s_%02d'%(name,k)))
    j.press('a',30)
    if j.ow() and k>5: break
big(fs,f'{JJP_SCR}/final_a/pairs/_%s.png'%name,cols=6,scale=1)
j.save(f'{JJP_SCR}/final_a/ss/%s_after.jp.ss'%name)
