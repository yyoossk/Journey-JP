import sys,glob,os,hashlib
from PIL import Image
out=sys.argv[1]; dirs=sys.argv[2:]
seen=set(); keep=[]
for d in dirs:
    for f in sorted(glob.glob('/tmp/final_b/sw/%s/*_*.png'%d)):
        if os.path.basename(f).startswith('_'): continue
        im=Image.open(f).convert('RGB'); s=im.crop((0,104,240,160))
        px=s.getpixel((20,40))
        r,g,b=im.getpixel((120,150))
        if not (r>200 and g>200 and b>200): continue
        h=hashlib.md5(s.tobytes()).hexdigest()
        if h in seen: continue
        seen.add(h)
        # skip if no text box (mostly uniform dark/white check)
        keep.append((d,s))
c=6; rows=(len(keep)+c-1)//c
W=Image.new('RGB',(240*c,56*rows),(255,0,255))
for i,(d,s) in enumerate(keep): W.paste(s,((i%c)*240,(i//c)*56))
for k in range(0,rows,24):
    W.crop((0,56*k,240*c,56*min(rows,k+24))).save('%s_%d.png'%(out,k//24))
print(len(keep),rows)
