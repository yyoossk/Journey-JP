import struct,sys,re
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
E_=open('roms/journey_v104.gba','rb').read()
J_=open(sys.argv[1],'rb').read()
LO,HI=0xFA0000,0xFB8000
o=LO
out=[]
while o<HI:
    if E_[o-1]==0xFF and E_[o]!=0xFF:
        j=E_.index(b'\xff',o); eb=E_[o:j]
        if J_[o:j+1]==E_[o:j+1] and sum(1 for x in eb if 0xBB<=x<=0xEE)>=3:
            s=dec(eb)
            if re.search('[A-Za-z]{2}',s) and len(s)<200: out.append((o,s))
        o=j+1
    else: o+=1
for o,s in out: print(hex(o),repr(s)[:80])
print(len(out))
