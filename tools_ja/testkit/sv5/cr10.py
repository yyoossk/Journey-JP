import sys,struct
from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n6.ss')
grp,num,wid=5,5,0
ev=g.r32(0x200529c); d=open('/tmp/sv5/full.gba','rb').read(); e=ev-0x8000000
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
    g.save_state('/tmp/sv5/w_pre.ss')
    g.run(1)
    sp=int(g.cmd('reg',13),16)
    if sp<0x3000000: print('frame',f); break
