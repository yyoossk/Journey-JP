from boot import *
from PIL import Image
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/'+__import__('os').environ.get('SAV','tb.sav')); g.load_state(sys.argv[1]); g.run(2)
for k in sys.argv[2].split(','):
    if k: g.press(k,4,0)
step=int(sys.argv[3]); N=12
w=Image.new('RGB',(240*4,160*3))
for i in range(N):
    g.run(step); g.shot('/tmp/sv5/_f.png'); w.paste(Image.open('/tmp/sv5/_f.png'),((i%4)*240,(i//4)*160))
w.save(sys.argv[4]); g.save_state('/tmp/sv5/film.ss')
