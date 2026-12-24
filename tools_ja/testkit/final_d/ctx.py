import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import enc,dec
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
j=open('/tmp/final_d/jp.gba','rb').read()
import numpy as np
a=np.frombuffer(d[:len(d)//4*4],dtype=np.uint32)
def s_at(buf,v):
    if not(0x8000000<=v<0xa000000): return None
    t=v-0x8000000; e=buf.find(b'\xff',t,t+50)
    if e<0: return None
    try: return dec(buf[t:e])
    except Exception: return '?'
for w in sys.argv[1:]:
    t=enc(w)+b'\xff'; i=0
    while True:
        i=d.find(t,i)
        if i<0: break
        if d[i-1] in (0xff,0):
            for s in (np.nonzero(a==0x8000000+i)[0]*4).tolist():
                nb=[s_at(d,int(a[s//4+k])) for k in (-4,-2,2,4)]
                print(w,hex(i),'slot',hex(s),'jp=',s_at(j,struct.unpack_from('<I',j,s)[0]),'| nb',nb)
        i+=1
