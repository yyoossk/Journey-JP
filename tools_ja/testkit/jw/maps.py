import sys,struct
sys.path.insert(0,'tools_ja')
from charmap import enc,dec,decj
us=open('roms/fr_us.gba','rb').read(); jp=open('roms/fr_jp_rev1.gba','rb').read()
s=enc('PALLET TOWN',jp=False)+b'\xff'
i=us.find(s); print(hex(i))
p=struct.pack('<I',0x08000000+i); t=us.find(p); print('ptr',hex(t))
# walk back to table start
def rd(r,o): return struct.unpack('<I',r[o:o+4])[0]
def isp(v,r): return 0x08000000<=v<0x08000000+len(r)
a=t
while isp(rd(us,a-4),us): a-=4
b=t
while isp(rd(us,b),us): b+=4
print('table',hex(a),(b-a)//4)
usn=[]
for o in range(a,b,4):
    q=rd(us,o)-0x08000000; e=us.index(b'\xff',q); usn.append(dec(us[q:e]))
print(usn[:5],usn[-5:])
# JP
s=enc('マサラタウン')+b'\xff'; i=jp.find(s); print('jp',hex(i))
t=jp.find(struct.pack('<I',0x08000000+i)); a2=t
while isp(rd(jp,a2-4),jp): a2-=4
b2=t
while isp(rd(jp,b2),jp): b2+=4
print('jtable',hex(a2),(b2-a2)//4)
jpn=[]
for o in range(a2,b2,4):
    q=rd(jp,o)-0x08000000; e=jp.index(b'\xff',q); jpn.append(decj(jp[q:e]))
# align: find offset of PALLET TOWN index in each
iu=usn.index('PALLET TOWN'); ij=jpn.index('マサラタウン')
import json
out={}
for k in range(len(usn)):
    j=k-iu+ij
    if 0<=j<len(jpn): out[usn[k]]=jpn[j]
json.dump(out,open('/tmp/jw/maps.json','w'),ensure_ascii=False,indent=0)
for k,v in out.items(): print(k,'=',v)
