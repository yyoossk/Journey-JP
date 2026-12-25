import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness'); sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from gba import GBA
from charmap import enc, decj
class E:
    def __init__(s, rom):
        s.g = GBA(rom); s.g.load_state(f'{JJP_SCR}/play104_a/st/d_r25f.jp.ss'); s.g.run(2)
        s.d = open(rom, 'rb').read()
    def wbytes(s, a, b):
        for i in range(0, len(b) - 3, 4): s.g.w32(a + i, struct.unpack_from('<I', b, i)[0])
        for i in range(len(b) & ~3, len(b)): s.g.w8(a + i, b[i])
    def call(s, fn, *a):
        regs = a[:4]; st = a[4:]
        sp = int(s.g.cmd('reg', 13), 16)
        for i, v in enumerate(st): s.g.w32(sp + 4 * i, v)
        return int(s.g.call(fn | 1, *regs).split()[0], 16)
    def rstr(s, a, n=400):
        b = s.g.read(a, n); return b[:b.index(0xff)] if 0xff in b else b
BUF, OUT = 0x0203F000, 0x0203F400
