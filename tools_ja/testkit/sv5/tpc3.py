from boot import *
from PIL import Image
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state('/tmp/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
w=Image.new('RGB',(240*4,160*3))
for i in range(12):
    g.run(8 if i<6 else 40); g.shot('/tmp/sv5/_t.png'); w.paste(Image.open('/tmp/sv5/_t.png'),((i%4)*240,(i//4)*160)); print(i,hex(g.pc()))
w.save('/tmp/sv5/tpc3.png')
