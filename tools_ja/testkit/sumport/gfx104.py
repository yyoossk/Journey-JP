"""v1.0.4 の gfx_cache 相当（テスト用）。roms/journey_v104.gba のゲーム自身の展開関数で展開する"""
import os, sys
ROOT = '/home/claude/Journey-JP'
CACHE = '/tmp/jw/gfx104'
DECOMP_WRAM = 0x081221D5
BUF = 0x02030000
_g = None
def get(addr, size, rom=os.path.join(ROOT, 'roms', 'journey_v104.gba'), decomp=DECOMP_WRAM, cache=CACHE):
    path = os.path.join(cache, '%07X_%X.bin' % (addr, size))
    if os.path.exists(path):
        return open(path, 'rb').read()
    global _g
    if _g is None:
        sys.path.insert(0, os.path.join(ROOT, 'tools_ja', 'harness'))
        from gba import GBA
        _g = GBA(rom)
        _g.run(60)
    _g.call(decomp, 0x08000000 + addr, BUF)
    data = _g.read(BUF, size)
    os.makedirs(cache, exist_ok=True)
    open(path, 'wb').write(data)
    return data
