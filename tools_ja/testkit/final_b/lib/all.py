import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,glob,os,hashlib,collections; sys.path.insert(0,f'{JJP_TK}/final_b/lib'); from j import sheet
from PIL import Image
for d in sys.argv[1:]:
    fs=sorted(f for f in glob.glob(f'{JJP_SCR}/final_b/sw/%s/*_*.png'%d) if not os.path.basename(f).startswith('_'))
    seen=collections.Counter(); keep=[]
    for f in fs:
        im=Image.open(f).convert('RGB')
        b=hashlib.md5(im.crop((0,104,240,160)).tobytes()).hexdigest()
        t=hashlib.md5(im.crop((120,0,240,104)).tobytes()).hexdigest()
        if seen[b]>=1 and seen[t]>=1: continue
        seen[b]+=1; seen[t]+=1; keep.append(f)
    for k in glob.glob(f'{JJP_SCR}/final_b/sw/%s/_all*.png'%d): os.remove(k)
    for k in range(0,len(keep),48):
        sheet(keep[k:k+48],f'{JJP_SCR}/final_b/sw/%s/_all%d.png'%(d,k//48))
    print(d,len(fs),len(keep))
