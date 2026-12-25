import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, glob
from PIL import Image
pre=sys.argv[1]; fs=sorted(glob.glob(f'{JJP_SCR}/play104_a/d/sh/%s_[ob][0-9]*.png'%pre))
ims=[Image.open(f) for f in fs]
H=sum(i.size[1] for i in ims)
out=Image.new('RGB',(976,H)); y=0
for i in ims: out.paste(i,(0,y)); y+=i.size[1]
n=(H+2399)//2400
for k in range(n): out.crop((0,k*2400,976,min(H,(k+1)*2400))).save(f'{JJP_SCR}/play104_a/d/sh/%s_all%d.png'%(pre,k))
print(n)
