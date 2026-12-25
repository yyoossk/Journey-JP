import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,hashlib; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
from PIL import Image
g=G('jp','items0'); g.run(5); g.keys('R w40 R w40 R w40 R w40 R w40')
crops=[]; seen=[]
for i in range(120):
    f=g.sh('bs'); im=Image.open(f).convert('RGB')
    h=hashlib.md5(im.tobytes()).hexdigest()
    if h in seen[-2:]: break
    seen.append(h)
    # find cursor row: crop list area + desc
    crops.append(im.crop((80,0,240,160)))
    g.pk('down',1,14)
print(len(crops))
W=160;H=160;cols=8
rows=(len(crops)+cols-1)//cols
o=Image.new('RGB',(W*cols,H*rows))
for i,c in enumerate(crops): o.paste(c,((i%cols)*W,(i//cols)*H))
o.save(f'{JJP_SCR}/fixfa/_bs.png')
