import sys;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from s import *
def dumpmap(d,G,k):
    out=[]
    h=G[k]
    for t,p in mapscripts(d,h):
        out.append('MAPSCRIPT %d'%t)
        if t in (2,4):
            q=p-R
            while struct.unpack_from('<H',d,q)[0]:
                out.append(' tbl var %04X == %d'%struct.unpack_from('<HH',d,q))
                out+=dis(d,u32(d,q+4)-R); q+=8
        else: out+=dis(d,p-R)
    o,w,c,b=events(d,h)
    for nm,lst in (('OBJ',o),('WARP',w),('COORD',c),('BG',b)):
        for x in lst:
            out.append('%s %s'%(nm,{kk:(hex(v) if isinstance(v,int) else v) for kk,v in x.items() if kk!='raw'}))
            sp=x.get('script',x.get('arg',0))
            if nm!='WARP' and sp>=R and not (nm=='BG' and x['kind']>=5): out+=dis(d,sp-R)
    return out
if __name__=='__main__':
    for n,tag in (('journey.gba','a'),('journey_v104.gba','b')):
        d=load(n);G=groups(d)
        for a in sys.argv[1:]:
            g,m=map(int,a.split(','))
            open('/tmp/v104/%s_%d_%d.txt'%(tag,g,m),'w').write('\n'.join(dumpmap(d,G,(g,m))))
