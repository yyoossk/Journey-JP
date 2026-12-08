"""家の中のステート（出口の前）で、出口の行き先を (group,num,warpId) に書きかえて外へ出る（テスト用）
python3 warpto.py in.ss out.ss group num warpId 'walk-steps'"""
import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state(sys.argv[1])
grp,num,wid=map(int,sys.argv[3:6])
ev=struct.unpack('<I',g.read(0x2000074,4))[0]
d=open('/home/claude/Journey-JP/work/journey_jp.gba','rb').read()
e=ev-0x8000000
cnt=d[e:e+4]; ptrs=struct.unpack_from('<IIII',d,e+4)
nw=cnt[1]; wp=ptrs[1]-0x8000000
warps=bytearray(d[wp:wp+8*nw])
for i in range(nw): warps[8*i+5]=wid; warps[8*i+6]=num; warps[8*i+7]=grp
FREE=0x0203FC00
for i,b in enumerate(warps): g.w8(FREE+0x20+i,b)
newev=bytes(cnt)+struct.pack('<IIII',ptrs[0],FREE+0x20,ptrs[2],ptrs[3])
for i,b in enumerate(newev): g.w8(FREE+i,b)
g.w32(0x2000074,FREE)
for st in sys.argv[6].split():
    k=st[0]; n=int(st[1:] or 1)
    m={'U':'up','D':'down','L':'left','R':'right'}
    if k in m: g.hold(m[k]); g.run(n); g.hold('none'); g.run(10)
    else: g.run(n)
g.run(200); g.shot('/tmp/s/warp.png'); g.save_state(sys.argv[2])
b=g.read(0x2036ea0,8); print('now',b[4],b[5])
