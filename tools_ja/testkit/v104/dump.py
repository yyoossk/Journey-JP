import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys;sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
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
            open(f'{JJP_TK}/v104%s_%d_%d.txt'%(tag,g,m),'w').write('\n'.join(dumpmap(d,G,(g,m))))
