import sys,struct,re
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
from romscan import CODE_END
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read(); j=open(sys.argv[1],'rb').read()
EN=set(range(0xBB,0xEF))|{0}
res={}
for x in range(0,CODE_END,4):
    v=struct.unpack_from('<I',j,x)[0]-0x08000000
    if not (0x300000<=v<0x1FF0000): continue
    if struct.unpack_from('<I',d,x)[0]-0x08000000!=v: continue
    e=j.find(b'\xff',v,v+600)
    if e<0 or e-v<4: continue
    b=j[v:e]
    if b!=d[v:e]: continue
    letters=sum(1 for c in b if 0xBB<=c<=0xEE)
    if letters<3 or letters< len(b)*0.6: continue
    if v and d[v-1] not in (0xff,0): continue
    res.setdefault(v,[]).append(x)
for v in sorted(res):
    print('%07X'%v, ' '.join('%06X'%x for x in res[v][:3]), repr(dec(d[v:d.find(b'\xff',v)]))[:120])
