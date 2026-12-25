import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness'); sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from gba import GBA
from charmap import enc, decj
rom = sys.argv[1]
g = GBA(rom); g.load_state(f'{JJP_SCR}/play104_a/st/d_r25f.jp.ss'); g.run(5)
buf = 0x0203F000
def brk(s, W=196, L=2, tog=1):
    b = enc(s) + b'\xff'
    for i, x in enumerate(b): g.w8(buf + i, x)
    sp = int(g.cmd('reg', 13), 16); g.w32(sp, tog)
    g.call(0x0819D0D1, buf)
    g.call(0x0819D759, buf, W, L, 0)
    out = g.read(buf, 300); return decj(out[:out.index(0xff)])
if __name__ == '__main__':
    print(brk(sys.argv[2]))
