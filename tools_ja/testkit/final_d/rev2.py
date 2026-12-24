# rev.py mapname [ver] -> JP-only review sheet(s), dedup by bottom text area
import sys,glob,hashlib,re,os
from PIL import Image
name=sys.argv[1]; ver=sys.argv[2] if len(sys.argv)>2 else 'jp'
cols=8; per=56
fs=glob.glob('/tmp/final_d/shots/%s_[0-9][0-9]_%s_[0-9][0-9].png'%(name,ver))+glob.glob('/tmp/final_d/shots/%s_[0-9][0-9]_bt_%s_[0-9][0-9][0-9].png'%(name,ver))
def key(f):
    m=re.search(r'_(\d\d)_(?:bt_)?%s_(\d+)\.png'%ver,f); return (int(m.group(1)),'_bt_' in f,int(m.group(2)))
fs.sort(key=key)
rows=[];seen=set()
for f in fs:
    im=Image.open(f).convert('RGB')
    h=hashlib.md5(im.crop((0,104,240,160)).tobytes()).hexdigest()
    h2=hashlib.md5(im.crop((0,0,240,40)).tobytes()).hexdigest()
    if not key(f)[1]:
        bx=im.crop((10,118,230,152)).convert('L'); wr=sum(1 for p in bx.getdata() if p>200)/bx.width/bx.height
        if wr<0.3: continue
    k=(key(f)[0],h,h2 if key(f)[1] else '')
    if k in seen: continue
    seen.add(k); rows.append(f)
out=[]
for p in range(0,len(rows),per):
    ch=rows[p:p+per]
    im=Image.new('RGB',(241*cols,161*((len(ch)+cols-1)//cols)),(60,60,60))
    for i,f in enumerate(ch): im.paste(Image.open(f).convert('RGB'),((i%cols)*241,(i//cols)*161))
    o='/tmp/final_d/shots/Q_%s_%s_%d.png'%(name,ver,p//per); im.save(o); out.append(o)
open('/tmp/final_d/shots/Q_%s_%s.lst'%(name,ver),'w').write('\n'.join(rows))
print(name,len(fs),'->',len(rows),'frames',len(out),'pages')
