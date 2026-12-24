import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec,decj
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
j=open(sys.argv[3] if len(sys.argv)>3 else '/tmp/final_d/jp.gba','rb').read()
def s(buf,v,f):
    if not(0x8000000<=v<0xa000000): return '-'
    t=v-0x8000000; e=buf.find(b'\xff',t,t+80)
    if e<0: return '-'
    try: return f(buf[t:e])
    except Exception: return '?'
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
for a in range(lo,hi,4):
    v=struct.unpack_from('<I',d,a)[0]; w=struct.unpack_from('<I',j,a)[0]
    print(hex(a),s(d,v,dec),'=>',s(j,w,decj))
