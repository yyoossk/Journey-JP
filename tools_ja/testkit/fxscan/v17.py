import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(f'{JJP_SCR}/fx2.gba')
g.load_state(f'{JJP_SCR}/fxscan/menu.ss')
for k,i in enumerate([687,655,656,689,925,928,962,963,964,966,638]):
    g.w16(0x20145f8+4*k,i); g.w16(0x20145fa+4*k,0xAC65)
for k in range(4): g.press('UP'); g.run(10)
g.press('A'); g.run(120)
g.press('LEFT'); g.run(30); g.press('LEFT'); g.run(30)
ims=[]
for j in range(11):
    g.shot('sh/r.png'); ims.append(Image.open('sh/r.png').copy())
    g.press('DOWN'); g.run(20)
g.close()
W=Image.new('RGB',(240*4,160*3))
for j,im in enumerate(ims): W.paste(im,(240*(j%4),160*(j//4)))
W.save('sh/r_all.png')
