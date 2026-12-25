import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba',sav=f'{JJP_SCR}/kitchk/sav/t13.sav')
fs=[]
for i in range(8):
    g.run(300); f=f'{JJP_SCR}/kitchk/shots/t13_%d.png'%i; g.shot(f); fs.append(f)
    if i==3: g.press('start')
ims=[Image.open(f).convert('RGB') for f in fs]
M=Image.new('RGB',(240*4,160*2))
for i,im in enumerate(ims): M.paste(im,((i%4)*240,(i//4)*160))
M.save(f'{JJP_SCR}/kitchk/t13.png'); g.close()
