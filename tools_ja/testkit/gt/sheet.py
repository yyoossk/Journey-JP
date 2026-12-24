import sys,os
from PIL import Image
d=sys.argv[1]; fs=sorted(f for f in os.listdir(d) if f.endswith('.png') and not f.startswith('sheet'))
fs=fs[int(sys.argv[2]) if len(sys.argv)>2 else 0:][:12]
W=Image.new('RGB',(240*3,160*((len(fs)+2)//3)))
for i,f in enumerate(fs): W.paste(Image.open(os.path.join(d,f)),((i%3)*240,(i//3)*160))
W.save(os.path.join(d,'sheet.png')); print(fs)
