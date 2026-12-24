from boot import *
import sys
rom,sav,out=sys.argv[1:4]
g=boot(rom,sav,'x')
for i in range(15): g.press('B'); g.run(40)
g.run(200)
g.save_state(out); g.shot(out+'.png')
print([hex(g.r16(0x200a4ac+8*i+4)) for i in range(5)])
g.close()
