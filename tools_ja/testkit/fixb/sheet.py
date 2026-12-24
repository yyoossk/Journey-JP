import sys
from PIL import Image
out=sys.argv[1]; fs=sys.argv[2:]
cols=4
W,H=240,160
rows=(len(fs)+cols-1)//cols
im=Image.new('RGB',(W*cols,H*rows))
for i,f in enumerate(fs):
    try: im.paste(Image.open(f).convert('RGB'),((i%cols)*W,(i//cols)*H))
    except Exception as e: pass
im.save(out)
