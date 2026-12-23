import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
exec(open('/tmp/v105work/mapdiff.py').read().split("d4=open")[0])
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
T0=0xf8c204-8*0x58
def sec(m):
    p=struct.unpack_from('<I',d,T0+8*m)[0]-0x08000000
    try: return dec(d[p:d.index(b'\xff',p)])
    except: return '?'
print(sec(0),sec(0x57),sec(0x58),sec(0x65))
M=maps(d)
import json
out={}
for k,h in M.items():
    out['%d,%d'%k]=sec(d[h+0x14])
json.dump(out,open('/tmp/v105work/mapnames.json','w'),ensure_ascii=False)
