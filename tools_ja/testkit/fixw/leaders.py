import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, re
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from charmap import dec, decj, enc
EN = open(f'{JJP_ROOT}/roms/journey_v104.gba', 'rb').read()
JP = open(f'{JJP_SCR}/fixw/cur.gba', 'rb').read()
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
