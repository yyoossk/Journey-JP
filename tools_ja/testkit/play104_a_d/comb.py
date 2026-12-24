import sys, glob
from PIL import Image
pre=sys.argv[1]; fs=sorted(glob.glob('/tmp/play104_a/d/sh/%s_[ob][0-9]*.png'%pre))
ims=[Image.open(f) for f in fs]
H=sum(i.size[1] for i in ims)
out=Image.new('RGB',(976,H)); y=0
for i in ims: out.paste(i,(0,y)); y+=i.size[1]
n=(H+2399)//2400
for k in range(n): out.crop((0,k*2400,976,min(H,(k+1)*2400))).save('/tmp/play104_a/d/sh/%s_all%d.png'%(pre,k))
print(n)
