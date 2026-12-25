import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re,glob,hashlib
from PIL import Image
names=sys.argv[2:]; out=sys.argv[1]
fs=[]
for n in names:
    try: L=[l for l in open(f'{JJP_SCR}/final_d/shots/Q_%s_jp.lst'%n).read().split('\n') if l]
    except: continue
    bt=[l for l in L if '_bt_' in l]
    keep=[l for l in L if '_bt_' not in l]
    # battle: keep frames whose bottom text has "しょうぶに" i.e. last ones: keep last 3 per target
    by={}
    for l in bt: by.setdefault(re.search(r'_(\d\d)_bt_',l).group(1),[]).append(l)
    for k,v in by.items(): keep+=v[:1]+v[-3:]
    keep.sort(key=lambda l:(int(re.search(r'_(\d\d)_(?:bt_)?jp',l).group(1)),'_bt_' in l,l))
    fs+=keep
cols=8;per=64
for p in range(0,len(fs),per):
    ch=fs[p:p+per]
    im=Image.new('RGB',(241*cols,161*((len(ch)+cols-1)//cols)),(60,60,60))
    for i,f in enumerate(ch): im.paste(Image.open(f).convert('RGB'),((i%cols)*241,(i//cols)*161))
    im.save(f'{JJP_SCR}/final_d/shots/O_%s_%d.png'%(out,p//per))
print(len(fs),(len(fs)+per-1)//per)
