import sys,struct,json
import numpy as np
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
u=lambda o:struct.unpack_from('<I',d,o)[0]
def refs(a):
    p=struct.pack('<I',a|0x8000000); out=[];i=d.find(p)
    while i!=-1: out.append(i); i=d.find(p,i+1)
    return out
T=0x133ca1c
M=json.load(open('/tmp/final_d/maps.json'))
evs=[]
for gi,j,*_ in M:
    h=u(u(T+4*gi)-0x8000000+4*j)-0x8000000; ev=u(h+4)-0x8000000
    no,nw,nc,nb=d[ev:ev+4]; op=u(ev+4)-0x8000000; bp=u(ev+16)-0x8000000
    for k in range(no): evs.append((u(op+24*k+16)-0x8000000,gi+34,j,'o',struct.unpack_from('<hh',d,op+24*k+4)))
    for k in range(nb): evs.append((u(bp+12*k+8)-0x8000000,gi+34,j,'b',struct.unpack_from('<hh',d,bp+12*k)))
    ms=u(h+8)-0x8000000
for a in map(lambda s:int(s,16),sys.argv[1:]):
    for r in refs(a):
        near=[e for e in evs if r-0x400<=e[0]<=r]
        near.sort(key=lambda e:-e[0])
        print(hex(a),'ref',hex(r),near[:3])
def owner(r):
    near=[e for e in evs if r-0x600<=e[0]<=r]; near.sort(key=lambda e:-e[0]); return near[:1]
if __name__=='__main__' and len(sys.argv)==1: pass
