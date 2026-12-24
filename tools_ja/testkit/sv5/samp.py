from boot import *
import sys,collections
sys.path.insert(0,'/tmp/sv5/dis'); from lib import *
import bisect
d=V4()
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state(sys.argv[1])
keys=sys.argv[2].split(',') if len(sys.argv)>2 else []
c=collections.Counter()
for k in keys: g.press(k,4,0)
for i in range(1500):
    g.bp(0,1997,'/tmp/sv5/_s.txt'); p=g.pc()
    if 0x8000000<=p<0x9000000:
        f=d.fs[bisect.bisect_right(d.fs,p)-1]; c[f]+=1
for f,n in c.most_common(40): print(hex(f),n)
