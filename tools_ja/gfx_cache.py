"""ROM の中の圧縮した絵（tANS・LZ77）を、テスト道具（mGBA）でゲーム自身の展開の関数を呼んで展開し、
work/gfx/<場所>.bin に置いておく。tANS の展開を Python で作らなくてすむように。"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'work', 'gfx')
DECOMP_WRAM = 0x08145D35        # DecompressDataWithHeaderWram(src, dest)
BUF = 0x02030000
_g = None


def get(addr, size):
    path = os.path.join(CACHE, '%07X_%X.bin' % (addr, size))
    if os.path.exists(path):
        return open(path, 'rb').read()
    global _g
    if _g is None:
        sys.path.insert(0, os.path.join(ROOT, 'tools_ja', 'harness'))
        from gba import GBA
        _g = GBA(os.path.join(ROOT, 'roms', 'journey.gba'))
        _g.run(60)          # ヒープの準備ができるまで
    _g.call(DECOMP_WRAM, 0x08000000 + addr, BUF)
    data = _g.read(BUF, size)
    os.makedirs(CACHE, exist_ok=True)
    open(path, 'wb').write(data)
    return data
