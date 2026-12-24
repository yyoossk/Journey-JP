from boot import *
from PIL import Image
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state(sys.argv[1]); g.run(2)
keys=sys.argv[2].split(',')
w=Image.new('RGB',(240*4,160*((len(keys)+3)//4)))
for i,k in enumerate(keys):
    g.press(k); g.run(60)
    ch=g.r32(0x203C2EC+0xC); print(k, g.r8(ch+0x10))
    g.shot('/tmp/sv5/_k.png'); w.paste(Image.open('/tmp/sv5/_k.png'),((i%4)*240,(i//4)*160))
w.save(sys.argv[3]); g.save_state('/tmp/sv5/chk.ss')
