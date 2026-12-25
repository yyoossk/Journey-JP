import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
T=0x3006F78
shots=[]
def run(mode,out):
    g=GBA(JJP_ROM); g.load_state(f'{JJP_SCR}/engl/fb/_h.ss'); g.hold('a'); g.run(70); g.hold('none')
    if mode=='win':
        for i in (4,5): g.w16(T+40*i+8+18,1919)
        g.hold('a'); g.run(10); g.hold('none')
        for k in range(5): g.run(45); f=f'{JJP_TK}/eng_left%s_%d.png'%(out,k); g.shot(f); shots.append(f)
    else:
        for k in range(4):
            g.press('b',4,10); g.run(40); f=f'{JJP_TK}/eng_left%s_%d.png'%(out,k); g.shot(f); shots.append(f)
    g.close()
run('win','fw'); run('b','fb')
ims=[Image.open(f) for f in shots]; W,H=ims[0].size
c=Image.new('RGB',(W*5,H*2))
for i,im in enumerate(ims): c.paste(im,((i%5)*W,(i//5)*H))
c.save(f'{JJP_SCR}/engl/fish_sheet.png')
