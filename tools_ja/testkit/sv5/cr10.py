import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/n6.ss')
grp,num,wid=5,5,0
ev=g.r32(0x200529c); d=open(f'{JJP_SCR}/sv5/full.gba','rb').read(); e=ev-0x8000000
cnt=d[e:e+4]; ptrs=struct.unpack_from('<IIII',d,e+4); nw=cnt[1]; wp=ptrs[1]-0x8000000
warps=bytearray(d[wp:wp+8*nw])
for i in range(nw): warps[8*i+5]=wid; warps[8*i+6]=num; warps[8*i+7]=grp
FREE=0x0203FC00
for i,b in enumerate(warps): g.w8(FREE+0x20+i,b)
newev=bytes(cnt)+struct.pack('<IIII',ptrs[0],FREE+0x20,ptrs[2],ptrs[3])
for i,b in enumerate(newev): g.w8(FREE+i,b)
g.w32(0x200529c,FREE)
g.hold('up'); g.run(20); g.hold('none')
for f in range(300):
    g.save_state(f'{JJP_SCR}/sv5/w_pre.ss')
    g.run(1)
    sp=int(g.cmd('reg',13),16)
    if sp<0x3000000: print('frame',f); break
