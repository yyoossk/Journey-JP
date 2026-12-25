"""ROM の中の圧縮した絵（tANS・LZ77）を、テスト道具（mGBA）でゲーム自身の展開の関数を呼んで展開し、
work/gfx_v104/<場所>_<大きさ>.bin に置いておく（v1.0.4 の場所。v1.0.1 の work/gfx/ との対応は work/gfx_v104_map.json）。tANS の展開を Python で作らなくてすむように。"""
import os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'work', 'gfx_v104')
DECOMP_WRAM = 0x081221D5        # DecompressDataWithHeaderWram(src, dest)（v1.0.4。v1.0.1 は 0x08145D35）
BUF = 0x02030000                # v1.0.4 でも 起動〜さいしょから の間は書かれない（0x2030000〜0x2035400 は未使用）
_g = None


def get(addr, size):
    path = os.path.join(CACHE, '%07X_%X.bin' % (addr, size))
    if os.path.exists(path):
        return open(path, 'rb').read()
    global _g
    if _g is None:
        sys.path.insert(0, os.path.join(ROOT, 'tools_ja', 'harness'))
        from gba import GBA
        _g = GBA(os.path.join(ROOT, 'roms', 'journey_v104.gba'))
        _g.run(60)          # ヒープの準備ができるまで
    # 前の展開の残りが入らないように、先に 0 でうめる（展開した大きさより大きく読むときのため）
    zero = os.path.join(tempfile.gettempdir(), '_gfx_zero_%d.bin' % os.getpid())
    open(zero, 'wb').write(bytes(size))
    _g.cmd('poke', '%X' % BUF, zero)
    _g.call(DECOMP_WRAM, 0x08000000 + addr, BUF)
    data = _g.read(BUF, size, tmp=os.path.join(tempfile.gettempdir(), '_gfx_dump_%d.bin' % os.getpid()))
    os.makedirs(CACHE, exist_ok=True)
    open(path, 'wb').write(data)
    return data
