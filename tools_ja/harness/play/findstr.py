import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
d=open(f'{JJP_ROOT}/roms/journey.gba','rb').read(); j=open(f'{JJP_ROOT}/work/journey_jp.gba','rb').read()
tab={}
for b in range(256):
    c=dec(bytes([b]))
    if len(c)==1 and c not in tab: tab[c]=b
en=lambda s: bytes(tab[c] for c in s)
for k in sys.argv[1:]:
    kk=en(k)+b'\xff'; i=d.find(kk)
    while i>=0:
        p=struct.pack('<I',0x8000000+i); x=d.find(p); r=[]
        while x>=0: r.append(hex(x)); x=d.find(p,x+1)
        print(repr(k),hex(i),'prev',hex(d[i-1]),r[:4],'JP' if j[i:i+2]!=d[i:i+2] else 'EN', 'ptrJP' if r and any(j[int(q,16):int(q,16)+4]!=p for q in r) else '')
        i=d.find(kk,i+1)
