import sys,hashlib; sys.path.insert(0,'/tmp/fixfa'); from fa import *
from PIL import Image
g=G('jp','items0'); g.run(5); g.keys('R w40 R w40 R w40 R w40 R w40')
crops=[]; seen=[]
for i in range(120):
    f=g.sh('bs'); im=Image.open(f).convert('RGB')
    h=hashlib.md5(im.tobytes()).hexdigest()
    if h in seen[-2:]: break
    seen.append(h)
    # find cursor row: crop list area + desc
    crops.append(im.crop((80,0,240,160)))
    g.pk('down',1,14)
print(len(crops))
W=160;H=160;cols=8
rows=(len(crops)+cols-1)//cols
o=Image.new('RGB',(W*cols,H*rows))
for i,c in enumerate(crops): o.paste(c,((i%cols)*W,(i//cols)*H))
o.save('/tmp/fixfa/_bs.png')
