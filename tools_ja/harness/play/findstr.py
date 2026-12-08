import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
d=open('/home/claude/Journey-JP/roms/journey.gba','rb').read(); j=open('/home/claude/Journey-JP/work/journey_jp.gba','rb').read()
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
