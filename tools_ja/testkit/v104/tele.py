"""python3 tele.py out.ss group(runtime) num x y [in.ss]  -- v1.0.4 用 (map coords)"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
ROM = f'{JJP_ROOT}/roms/journey_v104.gba'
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
    g = GBA(ROM); g.load_state(sys.argv[6] if len(sys.argv) > 6 else f'{JJP_SCR}/v104/v104_home.ss')
    tele(g, *map(int, sys.argv[2:6]))
    g.save_state(sys.argv[1]); g.shot(sys.argv[1] + '.png')
