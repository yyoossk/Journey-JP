import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']=sys.argv[1]
from f import *
m=M('se0',('jp','e5'),'trw_w'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90')
for t in m.G:
    lit={'jp':0x0203cd64}.get(t)
    import struct
    g=m.G[t]
    rom=open(V[t]['rom'],'rb').read()
    # find gWindows literal used by GetWindowAttribute-like function in each ROM: search pattern
    pat=bytes.fromhex('4200034b121892009b18d878c0007047')
    o=rom.find(pat); base=struct.unpack_from('<I',rom,o+16)[0]
    w=m.rd(t,base,12*8)
    for i in range(7): print(t,i,list(w[i*12:i*12+6]))
