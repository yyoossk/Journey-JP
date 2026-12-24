import sys, struct, re
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from charmap import dec, decj, enc
EN = open('/home/claude/Journey-JP/roms/journey_v104.gba', 'rb').read()
JP = open('/tmp/fixw/cur.gba', 'rb').read()
R = 0x08000000
def ids(name):
    b = enc(name, jp=False) + b'\xff'; i = -1; r = []
    while True:
        i = EN.find(b, i + 1)
        if i < 0: break
        if 0x580000 < i < 0x5c0000 and (i - 0x593688) % 52 == 0: r.append(315 + (i - 0x593688) // 52)
    return r
def txt(d, p, f):
    o = p - R
    if not (0 <= o < len(d)): return None
    e = d.find(b'\xff', o, o + 1500)
    if e < 0: return None
    return f(d[o:e])
seen = set(); seenv = set()
for name in sys.argv[1:]:
    for tid in ids(name):
        pat = b'\x5c' + bytes([0])  # placeholder
        for m in re.finditer(re.escape(struct.pack('<H', tid)), EN[:0x1000000]):
            j = m.start()
            if EN[j - 3] != 0x5c or j < 0x300000: continue
            # 近くのテキストのポインタ
            print('=====', name, tid, hex(j))
            for k in range(j - 0x180, j + 0x180):
                v = struct.unpack_from('<I', EN, k)[0]
                if not (R + 0x300000 <= v < R + 0x1000000): continue
                if k in seen or EN[v - R - 1] != 0xff or v in seenv: continue
                seenv.add(v)
                te = txt(EN, v, dec)
                if not te or len(te) < 12 or not re.search(r'[a-z]{3}', te): continue
                pj = struct.unpack_from('<I', JP, k)[0]
                tj = txt(JP, pj, decj)
                seen.add(k)
                print('--', hex(k), hex(v - R)); print('EN', te); print('JP', tj)
