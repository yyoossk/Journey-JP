import sys,glob,hashlib,os
sys.path.insert(0,'/tmp/final_d/lib')
from f import sheet
from PIL import Image
name=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 4
per=int(sys.argv[4]) if len(sys.argv)>4 else 40
fs=sorted(glob.glob('/tmp/final_d/shots/%s_[0-9][0-9][0-9]_jp.png'%name))
rows=[];last=None
for f in fs:
    e=f.replace('_jp.png','_e5.png')
    h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last: rows.append([f,e if os.path.exists(e) else None])
    last=h
for p in range(0,len(rows),per):
    sheet(rows[p:p+per],'/tmp/final_d/shots/%s_%d.png'%(out,p//per),cols)
print(len(rows),'unique')
