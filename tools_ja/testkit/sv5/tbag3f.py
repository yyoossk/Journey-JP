from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/bag.sav'); g.load_state(sys.argv[1]); g.run(5)
seq=sys.argv[2].split(',')
for j,k in enumerate(seq):
    k,n=(k.split(':')+['1'])[:2]
    for i in range(int(n)): g.press(k,4,20)
    g.run(30); g.shot('/tmp/sv5/c%d.png'%j)
g.save_state(sys.argv[3])
from PIL import Image
ims=[Image.open('/tmp/sv5/c%d.png'%i) for i in range(len(seq))]
W=Image.new('RGB',(240*3,160*((len(seq)+2)//3)));[W.paste(im,(240*(i%3),160*(i//3))) for i,im in enumerate(ims)];W.save('/tmp/sv5/bs.png')
