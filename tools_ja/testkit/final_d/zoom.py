import sys,glob,hashlib
from PIL import Image
# zoom.py pattern idx out  -> builds jp|e5 pair x2 for the idx-th unique frame
name,idxs,out=sys.argv[1],sys.argv[2],sys.argv[3]
fs=sorted(glob.glob('/tmp/final_d/shots/%s_[0-9][0-9][0-9]_jp.png'%name))
rows=[];last=None
for f in fs:
    h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last: rows.append(f)
    last=h
ims=[]
for i in map(int,idxs.split(',')):
    f=rows[i]; e=f.replace('_jp.png','_e5.png')
    pair=Image.new('RGB',(484,160))
    pair.paste(Image.open(f).convert('RGB'),(0,0))
    try: pair.paste(Image.open(e).convert('RGB'),(244,0))
    except Exception: pass
    ims.append(pair); print(i,f)
W=Image.new('RGB',(968,320*len(ims)))
for k,p in enumerate(ims): W.paste(p.resize((968,320),Image.NEAREST),(0,320*k))
W.save(out)
