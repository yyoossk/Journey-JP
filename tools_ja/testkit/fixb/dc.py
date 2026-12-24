from fb import *
import struct
def setexp(d, slot, exp):
    for i, g in enumerate(d.G):
        a = PARTY + 100 * slot
        m = bytearray(d.rd(i, a, 100))
        pid, otid = struct.unpack_from('<II', m, 0)
        key = pid ^ otid
        raw = bytearray(48)
        for k in range(12):
            struct.pack_into('<I', raw, 4 * k, struct.unpack_from('<I', m, 0x20 + 4 * k)[0] ^ key)
        p = ORDER[0][pid % 24]
        struct.pack_into('<I', raw, 12 * p + 4, exp)
        ck = 0
        for k in range(24): ck += struct.unpack_from('<H', raw, 2 * k)[0]
        g.w16(a + 0x1C, ck & 0xFFFF)
        for k in range(12):
            g.w32(a + 0x20 + 4 * k, struct.unpack_from('<I', raw, 4 * k)[0] ^ key)
    return pid
d=Duo('c_dc0')
w=events(d,1)[2]; print(w, d.pos(1))
for g in d.G: g.hold('down'); g.run(30); g.hold('none'); g.run(160)
print('out', d.loc(0), d.loc(1))
for g in d.G: g.hold('up'); g.run(30); g.hold('none'); g.run(160)
print('in', d.loc(0), d.loc(1), d.pos(1))
pid=setexp(d,2,117360)
print(approach(d,4,4,'up'), d.pos(1))
for k,key in enumerate(['a','a','a','a','down','down','a','a','a','a','b','b']):
    d.press(key,1,50); d.snap('dc_%02d'%k)
# あずけた ポケモンを SaveBlock1 の中で さがし、歩数を足す
for i,g in enumerate(d.G):
    sb=g.r32(SBP); buf=d.rd(i,sb,0x4000)
    j=buf.find(struct.pack('<I',pid))
    print('daycare at', i, hex(j))
    g.w32(sb+j+0x88, 20000)
for k,key in enumerate(['a','a','a','a','a','a','b','b']):
    d.press(key,1,50); d.snap('dc_b%02d'%k)
