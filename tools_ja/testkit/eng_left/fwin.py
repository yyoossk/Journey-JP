import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
T=0x3006F78; which=[int(x) for x in sys.argv[1].split(',')]
g=GBA(JJP_ROM); g.load_state(f'{JJP_SCR}/engl/fb/_h1.ss')
g.run(10)
for i in which: g.w16(T+40*i+8+18,1919)
fs=[]
for k in range(10):
    g.run(30 if k<5 else 60); f=f'{JJP_SCR}/engl/fw6_%d.png'%k; g.shot(f); fs.append(f)
    print(k,hex(g.r32(T+160)),g.r16(T+168))
    if k==5: g.hold('none')
g.close()
ims=[Image.open(f) for f in fs]; W,H=ims[0].size
c=Image.new('RGB',(W*5,H*2))
for i,im in enumerate(ims): c.paste(im,((i%5)*W,(i//5)*H))
c.save(f'{JJP_SCR}/engl/fish_sheet4.png')
