import sys; sys.path.insert(0,'/tmp/play104_a')
import nv, struct
nv.ROMS['jp']='/tmp/jp104_b.gba'
from PIL import Image
for st in sys.argv[1:]:
  ims=[]
  for v in ('en','jp'):
    g=nv.open_g(v,st); g.run(10)
    print(st,v,'map',hex(nv.mapid(g)[0]),'sec',hex(nv.mapid(g)[1]),nv.pos(g))
    f='/tmp/play104_a/d/sh/_i_%s_%s.png'%(st,v); g.shot(f); ims.append(f); g.close()
  im=Image.new('RGB',(484,160)); im.paste(Image.open(ims[0]),(0,0)); im.paste(Image.open(ims[1]),(244,0)); im.save('/tmp/play104_a/d/sh/i_%s.png'%st)
