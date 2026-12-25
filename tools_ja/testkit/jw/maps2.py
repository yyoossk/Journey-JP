import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,json
sys.path.insert(0,'tools_ja')
from charmap import enc,dec,decj
us=open('roms/fr_us.gba','rb').read(); jp=open('roms/fr_jp_rev1.gba','rb').read()
def rd(r,o): return struct.unpack('<I',r[o:o+4])[0]
def isp(v,r): return 0x08000000<=v<0x08000000+len(r)
def table(r,i,d):
    hits=[];st=0
    while True:
        t=r.find(struct.pack('<I',0x08000000+i),st)
        if t<0:break
        hits.append(t);st=t+1
    res=[]
    for t in hits:
        a=t
        while isp(rd(r,a-4),r): a-=4
        b=t
        while isp(rd(r,b),r): b+=4
        res.append((a,(b-a)//4,t))
    return res
for w in ['TANOBY RUINS','PALLET TOWN']:
    st=0
    while True:
        i=us.find(enc(w,jp=False)+b'\xff',st)
        if i<0:break
        print(w,hex(i),[(hex(a),n,hex(t)) for a,n,t in table(us,i,0)]); st=i+1
for w in ['アスカナいせき','マサラタウン']:
    st=0
    while True:
        i=jp.find(enc(w)+b'\xff',st)
        if i<0:break
        print(w,hex(i),[(hex(a),n,hex(t)) for a,n,t in table(jp,i,0)]); st=i+1
out={}
for k in range(109):
    q=rd(us,0x3f1cac+4*k)-0x08000000; e=us.index(b'\xff',q); u=dec(us[q:e])
    q=rd(jp,0x3b419c+4*k)-0x08000000; e=jp.index(b'\xff',q); j=decj(jp[q:e])
    out.setdefault(u.upper(),j); print(u,'=',j)
json.dump(out,open(f'{JJP_SCR}/jw/maps.json','w'),ensure_ascii=False)
