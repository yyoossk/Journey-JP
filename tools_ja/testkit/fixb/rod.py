import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re; sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read(); j=open(sys.argv[1],'rb').read()
lo,hi=int(sys.argv[2],16),int(sys.argv[3],16)
pat=re.compile(rb'[\x00\xbb-\xee\xab\xac\xad\xb4\xb8\xfe\xa1-\xaa\xb0\x1b]{6,}\xff')
for m in pat.finditer(d,lo,hi):
    a=m.start(); b=d[a:m.end()-1].lstrip(b'\x00'); a=m.end()-1-len(b)
    letters=sum(1 for c in b if 0xBB<=c<=0xEE)
    if letters<5: continue
    if j[a:m.end()]!=d[a:m.end()]: continue
    print('%07X'%a, repr(dec(b))[:110])
