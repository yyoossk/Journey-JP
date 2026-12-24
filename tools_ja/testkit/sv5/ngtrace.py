from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n5.ss')
shots=[]
for t in range(30):
    g.press('A'); g.run(26)
    if t%3==0: g.shot('/tmp/sv5/tr%d.png'%t); shots.append(t)
    print(t, hex(g.r32(0x3006A18+4)), hex(g.r32(0x3006A18)))
from PIL import Image
ims=[Image.open('/tmp/sv5/tr%d.png'%i) for i in shots]
W=Image.new('RGB',(240*5,160*2));[W.paste(im,(240*(i%5),160*(i//5))) for i,im in enumerate(ims)];W.save('/tmp/sv5/bs.png')
