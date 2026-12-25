import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,glob,hashlib,os
sys.path.insert(0,f'{JJP_TK}/final_d')
from f import sheet
from PIL import Image
name=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 4
per=int(sys.argv[4]) if len(sys.argv)>4 else 40
fs=sorted(glob.glob(f'{JJP_SCR}/final_d/shots/%s_[0-9][0-9][0-9]_jp.png'%name))
rows=[];last=None
for f in fs:
    e=f.replace('_jp.png','_e5.png')
    h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last: rows.append([f,e if os.path.exists(e) else None])
    last=h
for p in range(0,len(rows),per):
    sheet(rows[p:p+per],f'{JJP_SCR}/final_d/shots/%s_%d.png'%(out,p//per),cols)
print(len(rows),'unique')
