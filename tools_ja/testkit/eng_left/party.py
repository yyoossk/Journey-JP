import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
FAKE=0x0203FF00; fs=[]
for sid,win in ((12,0),(12,1),(11,1),(12,2)):
    g=GBA(JJP_ROM); g.load_state(f'{JJP_SCR}/fdx/ss/bag0_jp.ss'); g.run(20)
    g.press('start'); g.run(30); g.press('down'); g.run(20); g.press('a'); g.run(150)
    for i in range(16): g.w8(FAKE+i,0)
    g.w8(FAKE+4,win)
    g.call(0x082A650D, win, 0x11)
    g.call(0x08256851, sid, FAKE, 0)
    g.call(0x082A60B5, win, 3); g.run(5)
    f=f'{JJP_SCR}/engl/party_%d_%d.png'%(sid,win); g.shot(f); fs.append(f); g.close()
ims=[Image.open(f) for f in fs]; W,H=ims[0].size
c=Image.new('RGB',(W*4,H))
for i,im in enumerate(ims): c.paste(im,(i*W,0))
c.resize((W*8,H*2)).save(f'{JJP_SCR}/engl/party.png')
