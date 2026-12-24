import sys,re; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read(); j=open(sys.argv[1],'rb').read()
lo,hi=int(sys.argv[2],16),int(sys.argv[3],16)
pat=re.compile(rb'[\x00\xbb-\xee\xab\xac\xad\xb4\xb8\xfe\xa1-\xaa\xb0\x1b]{6,}\xff')
for m in pat.finditer(d,lo,hi):
    a=m.start(); b=d[a:m.end()-1].lstrip(b'\x00'); a=m.end()-1-len(b)
    letters=sum(1 for c in b if 0xBB<=c<=0xEE)
    if letters<5: continue
    if j[a:m.end()]!=d[a:m.end()]: continue
    print('%07X'%a, repr(dec(b))[:110])
