import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,glob,hashlib
from PIL import Image
# zoom.py pattern idx out  -> builds jp|e5 pair x2 for the idx-th unique frame
name,idxs,out=sys.argv[1],sys.argv[2],sys.argv[3]
fs=sorted(glob.glob(f'{JJP_SCR}/final_d/shots/%s_[0-9][0-9][0-9]_jp.png'%name))
rows=[];last=None
for f in fs:
    h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last: rows.append(f)
    last=h
ims=[]
for i in map(int,idxs.split(',')):
    f=rows[i]; e=f.replace('_jp.png','_e5.png')
    pair=Image.new('RGB',(484,160))
    pair.paste(Image.open(f).convert('RGB'),(0,0))
    try: pair.paste(Image.open(e).convert('RGB'),(244,0))
    except Exception: pass
    ims.append(pair); print(i,f)
W=Image.new('RGB',(968,320*len(ims)))
for k,p in enumerate(ims): W.paste(p.resize((968,320),Image.NEAREST),(0,320*k))
W.save(out)
