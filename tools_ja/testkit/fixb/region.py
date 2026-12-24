import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read(); j=open(sys.argv[1],'rb').read()
a=int(sys.argv[2],16); b=int(sys.argv[3],16)
while a<b:
    e=d.find(b'\xff',a)
    if e-a>=3: print(hex(a), 'JP' if j[a:e]!=d[a:e] else '--', repr(dec(d[a:e]))[:150])
    a=e+1
