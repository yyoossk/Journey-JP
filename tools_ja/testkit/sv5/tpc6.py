from boot import *
import sys,shutil
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
shutil.copy('/tmp/sv5/ngx.sav','/tmp/sv5/t6.sav')
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/t6.sav'); g.load_state('/tmp/sv5/n6.ss'); g.run(2)
b=int(sys.argv[1])
if b>=0: g.call(S['SetBoxMonAt'], b, 0, 0x2036130)
print(g.call(0x8220F0D,0)); g.run(30); g.close()
g=boot('/tmp/sv5/full.gba','/tmp/sv5/t6.sav','z')
for i in range(15): g.press('B'); g.run(40)
g.call(0x82617c1, 2); g.run(200); g.shot('/tmp/sv5/t6.png'); print(hex(g.pc()))
