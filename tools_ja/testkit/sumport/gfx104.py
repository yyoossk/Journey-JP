"""v1.0.4 の gfx_cache 相当（テスト用）。roms/journey_v104.gba のゲーム自身の展開関数で展開する"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, sys
ROOT = f'{JJP_ROOT}'
CACHE = f'{JJP_SCR}/jw/gfx104'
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
