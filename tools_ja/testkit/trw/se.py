import sys, struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
from f import *
import f
if len(sys.argv)>1: V['jp']['rom']=sys.argv[1]
m=M('se0',('jp','e5'),'trw'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
for i in range(8):
    m.keys('D W40 .')
    for t in m.G:
        o=m.rd(t,0x07000000,128*8)
        vis=[]
        for k in range(128):
            a0,a1,a2,_=struct.unpack_from('<4H',o,k*8)
            if (a0>>8)&3==2: continue
            vis.append((k,a1&0x1ff,a0&0xff,a2&0x3ff))
        print(i,t,vis[:12])
m.flush('trw_se',2)
