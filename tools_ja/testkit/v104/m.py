import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from fr_align import find_map_groups,u32,is_header,isp
R=0x8000000
def load(n): return open(f'{JJP_ROOT}/roms/'+n,'rb').read()
def groups(d):
    T,k=find_map_groups(d)
    gs=[]
    for i in range(80):
        v=u32(d,T+4*i)
        if v==0: gs.append(None); continue
        if not isp(d,v): break
        g=v-R
        if not (isp(d,u32(d,g)) and is_header(d,u32(d,g)-R)): break
        gs.append(g)
    out={}
    for i,g in enumerate(gs):
        if g is None: continue
        j=0
        while True:
            p=g+4*j
            if j and p in gs: break
            v=u32(d,p)
            if not isp(d,v) or not is_header(d,v-R): break
            out[(i,j)]=v-R; j+=1
    return out
def events(d,h):
    ev=u32(d,h+4)-R
    n=d[ev:ev+4]; L=[u32(d,ev+4+4*k)-R for k in range(4)]
    objs=[];warps=[];coords=[];bgs=[]
    for k in range(n[0]):
        o=L[0]+24*k; b=d[o:o+24]
        objs.append(dict(id=b[0],gfx=b[1],x=struct.unpack_from('<h',b,4)[0],y=struct.unpack_from('<h',b,6)[0],elev=b[8],mv=b[9],ttype=b[12],script=u32(b,16),flag=struct.unpack_from('<H',b,20)[0],raw=b.hex()))
    for k in range(n[1]):
        o=L[1]+8*k; b=d[o:o+8]
        warps.append(dict(x=struct.unpack_from('<h',b,0)[0],y=struct.unpack_from('<h',b,2)[0],elev=b[4],wid=b[5],num=b[6],grp=b[7]))
    for k in range(n[2]):
        o=L[2]+16*k; b=d[o:o+16]
        coords.append(dict(x=struct.unpack_from('<h',b,0)[0],y=struct.unpack_from('<h',b,2)[0],var=struct.unpack_from('<H',b,6)[0],val=struct.unpack_from('<H',b,8)[0],script=u32(b,12)))
    for k in range(n[3]):
        o=L[3]+12*k; b=d[o:o+12]
        bgs.append(dict(x=struct.unpack_from('<h',b,0)[0],y=struct.unpack_from('<h',b,2)[0],kind=b[5],arg=u32(b,8)))
    return objs,warps,coords,bgs
def mapscripts(d,h):
    ms=u32(d,h+8)-R; out=[]
    for k in range(20):
        t=d[ms+5*k]
        if t==0: break
        out.append((t,u32(d,ms+5*k+1)))
    return out
def layout(d,h):
    L=u32(d,h)-R
    w,hh,bp,mp,t1,t2=struct.unpack_from('<iiIIII',d,L)
    return w,hh,d[mp-R:mp-R+w*hh*2],t1,t2
def sect(d,h): return d[h+0x14]
