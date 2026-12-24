from boot import *
import sys
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(5)
g.watch(0x200352C,0x2003530)
print(g.call(0x8114779))
g.run(200); g.shot('/tmp/sv5/cr0.png')
g.wlog('/tmp/sv5/w6.txt')
print(hex(g.r32(0x200352C)))
g.save_state('/tmp/sv5/craft.ss')
