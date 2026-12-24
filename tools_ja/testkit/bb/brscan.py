import struct
d=open('roms/journey_v104.gba','rb').read()
R=[(0x240BBC,8),(0x240BC8,8),(0x193F6C,8),(0x1940B4,8),(0x0E7900,4),(0x23D92E,4),(0x23D968,4),(0x23DFCE,4),(0x23D992,4),(0x23E1F6,4),(0x23E258,4),(0x23DE08,4),(0x23F448,4)]
def tgt(a):
    h=struct.unpack_from('<H',d,a)[0]
    if h>>12==0xD and (h>>8)&0xF<0xE:
        o=h&0xFF; o=o-256 if o&0x80 else o; return [a+4+2*o]
    if h>>11==0x1C:
        o=h&0x7FF; o=o-2048 if o&0x400 else o; return [a+4+2*o]
    if h>>11==0x1E and a+2<len(d):
        h2=struct.unpack_from('<H',d,a+2)[0]
        if h2>>11==0x1F:
            o=((h&0x7FF)<<12)|((h2&0x7FF)<<1)
            if o&0x400000: o-=0x800000
            return [a+4+o]
    return []
for a in range(0,0x2A8B00,2):
    for t in tgt(a):
        for s,n in R:
            if s<t<s+n: print('branch from',hex(a),'into',hex(t),'(range',hex(s),')')
