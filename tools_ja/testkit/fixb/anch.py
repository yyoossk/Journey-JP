import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
os.chdir(f'{JJP_ROOT}')
import build
from charmap import enc,dec
tr=build.load_tr()
d=open('roms/journey_v104.gba','rb').read(); j=open(sys.argv[1],'rb').read()
out=[]
for en,jp in tr.items():
    try: e=enc(en)
    except Exception: continue
    if len(e)<4: continue
    b=e+b'\xff'
    i=d.find(b)
    while i>=0:
        if j[i:i+len(b)]==b:
            pv=d[i-1]
            al = (i%4==0 and d[i-1] in (8,9)) 
            ok = pv in (0xff,0) or al
            try: lj=len(enc(jp))
            except Exception: lj=999
            out.append((i,pv,ok,lj<=len(e),en,jp))
        i=d.find(b,i+1)
for o in sorted(out): print('%07X %02X %s %s %r -> %r'%(o[0],o[1],'ok' if o[2] else '..','fit' if o[3] else 'LONG',o[4][:70],o[5][:40]))
