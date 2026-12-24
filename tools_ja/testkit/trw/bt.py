import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import enc,dec,decj
R='/home/claude/Journey-JP/roms/'
us=open(R+'fr_us.gba','rb').read(); jp=open(R+'fr_jp_rev0.gba','rb').read()
def ptrs(d,off):
    p=struct.pack('<I',0x08000000+off); r=[];i=d.find(p)
    while i>=0: r.append(i); i=d.find(p,i+1)
    return r
def rd(d,o):
    e=d.index(b'\xff',o); return d[o:e]
s=enc("It’s super effective!",jp=False)
o=us.find(s+b'\xff'); print(hex(o), [hex(x) for x in ptrs(us,o)])
j=enc("こうかは ばつぐんだ！")
oj=jp.find(j+b'\xff'); print(hex(oj),[hex(x) for x in ptrs(jp,oj)])
import json
def isptr(d,a):
    v=struct.unpack('<I',d[a:a+4])[0]; return 0x08000000<=v<0x08000000+len(d)
def bounds(d,a):
    s=a
    while isptr(d,s-4): s-=4
    e=a
    while isptr(d,e): e+=4
    return s,e
su,eu=bounds(us,0x3fe284); sj,ej=bounds(jp,0x3c4250)
print(hex(su),hex(eu),(eu-su)//4,hex(sj),hex(ej),(ej-sj)//4)
ou=(0x3fe284-su)//4; oj=(0x3c4250-sj)//4; print(ou,oj)
M={}
for k in range(-min(ou,oj), min((eu-0x3fe284),(ej-0x3c4250))//4):
    pu=struct.unpack('<I',us[0x3fe284+4*k:][:4])[0]-0x08000000
    pj=struct.unpack('<I',jp[0x3c4250+4*k:][:4])[0]-0x08000000
    M[dec(rd(us,pu))]=decj(rd(jp,pj))
json.dump(M,open('bt.json','w'),ensure_ascii=False,indent=0)
print(len(M))
for e in list(M)[300:310]: print(repr(e),repr(M[e]))
