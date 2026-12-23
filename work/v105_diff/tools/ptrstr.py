import sys,numpy as np
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
def strs(path,hi):
    d=open(path,'rb').read()
    a=np.frombuffer(d,dtype=np.uint8).astype(np.uint32)
    v=a[:-3]|(a[1:-2]<<8)|(a[2:-1]<<16)|(a[3:]<<24)
    m=(v>=0x08000000)&(v<0x08000000+hi)
    T=np.unique(v[m]-0x08000000)
    out={}
    for t in T.tolist():
        if t<0x200000: continue
        e=d.find(b'\xff',t,t+3000)
        if e<0 or e-t<3: continue
        if d[t-1] not in (0xFF,0x00,0x02,0x03,0x01): continue
        s=d[t:e]
        L=sum(1 for b in s if 0xBB<=b<=0xEE)
        if L<3 or L<len(s)*0.5: continue
        try: x=dec(s)
        except: continue
        out.setdefault(x,t)
    return out
s4=strs('/home/claude/Journey-JP/roms/journey_v104.gba',0x1ff03dc)
s5=strs('/home/claude/Journey-JP/roms/journey_v105.gba',0x1f2e4a8)
b4='\x00'+'\x00'.join(s4)+'\x00'; b5='\x00'+'\x00'.join(s5)+'\x00'
new=sorted((a,t) for t,a in s5.items() if t not in s4 and (t+'\x00') not in b4)
gone=sorted((a,t) for t,a in s4.items() if t not in s5 and (t+'\x00') not in b5)
print(len(s4),len(s5),len(new),len(gone))
with open('pnew.txt','w') as f:
    for a,t in new: f.write('0x%X\t%s\n'%(a,t))
with open('pgone.txt','w') as f:
    for a,t in gone: f.write('0x%X\t%s\n'%(a,t))
