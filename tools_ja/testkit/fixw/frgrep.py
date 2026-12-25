import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import enc,decj
d=open(f'{JJP_ROOT}/roms/fr_jp_rev1.gba','rb').read()
seen=set()
for kw in sys.argv[1:]:
    b=enc(kw); i=-1; n=0
    while n<12:
        i=d.find(b,i+1)
        if i<0: break
        s=d.rfind(b'\xff',0,i)+1; e=d.index(b'\xff',i)
        if s in seen: continue
        seen.add(s)
        t=decj(d[s:e])
        if e-s<700: print(kw,'|',t.replace('\\n',' ').replace('\\p',' / ').replace('\\l',' ')); n+=1
