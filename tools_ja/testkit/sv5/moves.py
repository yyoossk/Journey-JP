import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
MV={'/home/claude/Journey-JP/roms/journey_v104.gba':0x96f700-0x40,'/home/claude/Journey-JP/roms/journey_v105.gba':0xabed40-0x40}
def mname(d,base,i):
    p=struct.unpack_from('<I',d,base+0x40*i)[0]-0x8000000
    return dec(d[p:p+40].split(b'\xff')[0]) if 0<p<len(d) else '?'
