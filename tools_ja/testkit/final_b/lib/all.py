import sys,glob,os,hashlib,collections; sys.path.insert(0,'/tmp/final_b/lib'); from j import sheet
from PIL import Image
for d in sys.argv[1:]:
    fs=sorted(f for f in glob.glob('/tmp/final_b/sw/%s/*_*.png'%d) if not os.path.basename(f).startswith('_'))
    seen=collections.Counter(); keep=[]
    for f in fs:
        im=Image.open(f).convert('RGB')
        b=hashlib.md5(im.crop((0,104,240,160)).tobytes()).hexdigest()
        t=hashlib.md5(im.crop((120,0,240,104)).tobytes()).hexdigest()
        if seen[b]>=1 and seen[t]>=1: continue
        seen[b]+=1; seen[t]+=1; keep.append(f)
    for k in glob.glob('/tmp/final_b/sw/%s/_all*.png'%d): os.remove(k)
    for k in range(0,len(keep),48):
        sheet(keep[k:k+48],'/tmp/final_b/sw/%s/_all%d.png'%(d,k//48))
    print(d,len(fs),len(keep))
