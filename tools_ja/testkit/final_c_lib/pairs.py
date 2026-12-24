# python3 pairs.py prefix_jp prefix_e5 out  (globs)
import sys,glob,hashlib
from f import sheet,SH
from PIL import Image
def files(p):
    fs=sorted(glob.glob(p)); out=[];last=None
    for f in fs:
        h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
        if h!=last: out.append(f)
        last=h
    return out
a=files(sys.argv[1]); b=files(sys.argv[2])
n=max(len(a),len(b)); rows=[[a[i] if i<len(a) else None, b[i] if i<len(b) else None] for i in range(n)]
for p in range(0,n,40): sheet(rows[p:p+40],'%s/%s_%d.png'%(SH,sys.argv[3],p//40),cols=4)
print(n)
