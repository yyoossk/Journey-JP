import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, collections
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from fr_align import find_map_groups, is_header
R=0x08000000
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
u32=lambda o: struct.unpack_from('<I',d,o)[0]
u16=lambda o: struct.unpack_from('<H',d,o)[0]
T,k=find_map_groups(d)
gs=[u32(T+4*i)-R for i in range(k)]
gid={}
for gi,g in enumerate(gs):
    j=0
    while True:
        p=g+4*j
        if j and p in gs: break
        v=u32(p)
        if not (R<=v<R+len(d)) or not is_header(d,v-R): break
        gid[v-R]=(gi,j); j+=1
def behs(h):
    L=u32(h)-R
    w,hh=u32(L),u32(L+4); mp=u32(L+12)-R; p=u32(L+16)-R; s=u32(L+20)-R; fr=d[L+0x18]
    NP=640 if fr in (1,2) else 512
    for i in range(w*hh):
        m=u16(mp+2*i)&0x3FF
        t,kk=(p,m) if m<NP else (s,m-NP)
        at=u32(t+16)-R
        raw=u32(at+4*kk) if fr==1 else u16(at+2*kk)
        b=(raw&0x1FF) if fr==1 else (raw&0xFF)
        yield i%w,i//w,b,raw,fr
if __name__=='__main__':
    targets=[int(x,16) for x in sys.argv[1:]]
    allb=collections.Counter()
    for h,(gi,j) in sorted(gid.items(),key=lambda x:x[1]):
        for x,y,b,raw,fr in behs(h):
            allb[b&0xFF]+=1
            if (b&0xFF) in targets: print('map %d.%d layout %X fr=%d beh %X at (%d,%d) raw %X'%(gi,j,u32(h)-R,fr,b,x,y,raw))
    import pickle; pickle.dump(dict(allb),open(f'{JJP_SCR}/engl/allb.pkl','wb'))
