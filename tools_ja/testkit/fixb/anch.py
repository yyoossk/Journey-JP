import sys,os,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
os.chdir('/home/claude/Journey-JP')
import build
from charmap import enc,dec
tr=build.load_tr()
d=open('roms/journey_v104.gba','rb').read(); j=open(sys.argv[1],'rb').read()
out=[]
for en,jp in tr.items():
    try: e=enc(en)
    except Exception: continue
    if len(e)<4: continue
    b=e+b'\xff'
    i=d.find(b)
    while i>=0:
        if j[i:i+len(b)]==b:
            pv=d[i-1]
            al = (i%4==0 and d[i-1] in (8,9)) 
            ok = pv in (0xff,0) or al
            try: lj=len(enc(jp))
            except Exception: lj=999
            out.append((i,pv,ok,lj<=len(e),en,jp))
        i=d.find(b,i+1)
for o in sorted(out): print('%07X %02X %s %s %r -> %r'%(o[0],o[1],'ok' if o[2] else '..','fit' if o[3] else 'LONG',o[4][:70],o[5][:40]))
