import sys,re,json
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
r4=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
r5=open('/home/claude/Journey-JP/roms/journey_v105.gba','rb').read()
def raw(d,lo,hi):
    pos=lo
    for p in d[lo:hi].split(b'\xff'):
        a=pos; pos+=len(p)+1
        if 3<=len(p)<=1500: yield a,p
def ok(t):
    letters=sum(c.isascii() and c.isalpha() for c in t)
    return letters>=3 and letters>=len(t)*0.45 and not any(0x3040<=ord(c)<=0x30ff for c in t)
def diff(a,b,lo,hi):
    out=[];seen=set()
    for ad,p in raw(a,lo,hi):
        try: t=dec(p)
        except Exception: continue
        if not ok(t): continue
        key=p[-40:]+b'\xff'
        if key in seen: continue
        seen.add(key)
        if b.find(key)<0:
            # also try the whole without trailing FF (text ending differently)
            out.append((ad,t))
    return out
new=diff(r5,r4,0x200000,0x1f2e4a8)
gone=diff(r4,r5,0x200000,0x1ff03dc)
print(len(new),len(gone))
with open('new.txt','w') as f:
    for a,t in new: f.write('%x\t%s\n'%(a,t))
with open('gone.txt','w') as f:
    for a,t in gone: f.write('%x\t%s\n'%(a,t))
