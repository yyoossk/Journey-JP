import sys
sys.path.insert(0,'/tmp/final_d/lib')
import f as F
F.SH='/tmp/kitchk/shots'
from PIL import Image
def sheet(fs,out,cols=4):
    ims=[Image.open(x).convert('RGB') for x in fs]
    w,h=ims[0].size; r=(len(ims)+cols-1)//cols
    M=Image.new('RGB',(w*cols,h*r))
    for i,im in enumerate(ims): M.paste(im,((i%cols)*w,(i//cols)*h))
    M.save(out)
