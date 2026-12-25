import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_TK}/final_d')
import f as F
F.SH=f'{JJP_SCR}/kitchk/shots'
from PIL import Image
def sheet(fs,out,cols=4):
    ims=[Image.open(x).convert('RGB') for x in fs]
    w,h=ims[0].size; r=(len(ims)+cols-1)//cols
    M=Image.new('RGB',(w*cols,h*r))
    for i,im in enumerate(ims): M.paste(im,((i%cols)*w,(i//cols)*h))
    M.save(out)
