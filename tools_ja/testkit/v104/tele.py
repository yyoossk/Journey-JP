"""python3 tele.py out.ss group(runtime) num x y [in.ss]  -- v1.0.4 用 (map coords)"""
import sys, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
ROM = '/home/claude/Journey-JP/roms/journey_v104.gba'
EVP = 0x200529c; SBP = 0x30054dc
def tele(g, grp, num, x, y):
    d = open(ROM, 'rb').read()
    ev = g.r32(EVP) - 0x8000000
    cnt = d[ev:ev + 4]; ptrs = struct.unpack_from('<IIII', d, ev + 4)
    nw = cnt[1]; wp = ptrs[1] - 0x8000000
    warps = bytearray(d[wp:wp + 8 * nw])
    for i in range(nw): warps[8*i+6] = 0x7F; warps[8*i+7] = 0x7F
    FREE = 0x0203FC00
    for i, b in enumerate(warps): g.w8(FREE + 0x20 + i, b)
    newev = bytes(cnt) + struct.pack('<IIII', ptrs[0], FREE + 0x20, ptrs[2], ptrs[3])
    for i, b in enumerate(newev): g.w8(FREE + i, b)
    g.w32(EVP, FREE)
    sb = g.r32(SBP)
    dyn = struct.pack('<bbbbhh', grp, num, -1, 0, x, y)
    for i, b in enumerate(dyn): g.w8(sb + 0x14 + i, b)
    for k, n in (('down', 16), ('down', 16), ('down', 16), ('left', 16), ('left', 16), ('down', 40)):
        g.hold(k); g.run(n); g.hold('none'); g.run(10)
    g.run(200)
    print('loc', g.read(sb, 8).hex())
if __name__ == '__main__':
    g = GBA(ROM); g.load_state(sys.argv[6] if len(sys.argv) > 6 else '/tmp/v104/v104_home.ss')
    tele(g, *map(int, sys.argv[2:6]))
    g.save_state(sys.argv[1]); g.shot(sys.argv[1] + '.png')
