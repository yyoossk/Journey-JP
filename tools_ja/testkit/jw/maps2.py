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
json.dump(out,open('/tmp/jw/maps.json','w'),ensure_ascii=False)
