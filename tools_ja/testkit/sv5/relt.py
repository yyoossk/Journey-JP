from boot import *
from PIL import Image
import sys
rom=sys.argv[1]; S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA(rom,sav='/tmp/sv5/rel.sav'); g.load_state(sys.argv[2]); g.run(2)
setat=0x81FEFF1 if 'nobox' in rom else S['SetBoxMonAt']
g.call(setat,0,0,0x2036130)
g.call(0x82617c1,0); g.run(200)
seq="A,DOWN,DOWN,DOWN,DOWN,A,UP,A,A,A,A".split(',')
w=Image.new('RGB',(240*4,160*3))
for i,k in enumerate(seq):
    g.press(k); g.run(80); g.shot('/tmp/sv5/_r.png'); w.paste(Image.open('/tmp/sv5/_r.png'),((i%4)*240,(i//4)*160))
w.save(sys.argv[3])
