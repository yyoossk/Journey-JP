import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,glob,os,hashlib
from PIL import Image
out=sys.argv[1]; dirs=sys.argv[2:]
seen=set(); keep=[]
for d in dirs:
    for f in sorted(glob.glob(f'{JJP_SCR}/fixfb_w/sw/%s/*_*.png'%d)):
        if os.path.basename(f).startswith('_'): continue
        im=Image.open(f).convert('RGB'); s=im.crop((0,104,240,160))
        px=s.getpixel((20,40))
        r,g,b=im.getpixel((120,150))
        if not (r>200 and g>200 and b>200): continue
        h=hashlib.md5(s.tobytes()).hexdigest()
        if h in seen: continue
        seen.add(h)
        # skip if no text box (mostly uniform dark/white check)
        keep.append((d,s))
c=6; rows=(len(keep)+c-1)//c
W=Image.new('RGB',(240*c,56*rows),(255,0,255))
for i,(d,s) in enumerate(keep): W.paste(s,((i%c)*240,(i//c)*56))
for k in range(0,rows,24):
    W.crop((0,56*k,240*c,56*min(rows,k+24))).save('%s_%d.png'%(out,k//24))
print(len(keep),rows)
