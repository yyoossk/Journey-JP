import sys,glob
from PIL import Image
fs=[]
for p in sys.argv[2:]: fs+=sorted(glob.glob(p))
c=min(6,len(fs)); im=Image.new('RGB',(240*c,160*((len(fs)+c-1)//c)))
for i,f in enumerate(fs): im.paste(Image.open(f).convert('RGB'),((i%c)*240,(i//c)*160))
im.save(sys.argv[1])
