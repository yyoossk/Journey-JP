import sys,glob,hashlib,os
from PIL import Image
name=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 8
per=int(sys.argv[4]) if len(sys.argv)>4 else 48
pat=sys.argv[5] if len(sys.argv)>5 else '/tmp/final_d/shots/%s_[0-9][0-9][0-9]_jp.png'
fs=sorted(glob.glob(pat%name))
rows=[];last=None
for f in fs:
    h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last: rows.append(f)
    last=h
for p in range(0,len(rows),per):
    ch=rows[p:p+per]
    im=Image.new('RGB',(241*cols,161*((len(ch)+cols-1)//cols)),(60,60,60))
    for i,f in enumerate(ch): im.paste(Image.open(f).convert('RGB'),((i%cols)*241,(i//cols)*161))
    im.save('/tmp/final_d/shots/%s_%d.png'%(out,p//per))
print(len(rows),'unique', (len(rows)+per-1)//per,'pages')
