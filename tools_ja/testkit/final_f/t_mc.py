from f import *
import sys
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
m=M('home',('jp','e5'),'mc')
m.warp(38,0,-1,-1,wid=0); m.keys('B B'); m.save('mc0')
for i in range(lo,hi):
    m.load('mc0')
    m.script(bytes([0x6f,0x00,0x00,i,0x00]))
    m.run(40); m.shot('mc_%02x'%i)
    print(i,{t:hex(m.cb2(t)) for t in m.G},flush=True)
m.flush('mcsheet_%02x'%lo,cols=2)
