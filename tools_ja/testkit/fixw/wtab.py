import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, json
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom = sys.argv[1]
d = open(rom, 'rb').read()
g = GBA(rom); g.load_state(f'{JJP_SCR}/play104_a/st/d_r25f.jp.ss'); g.run(2)
out = {}
for i in range(16):
    fid, fn = struct.unpack_from('<II', d, 0xFB5034 + 8 * i)
    if fid in (0, 1, 2, 7, 8):
        out[fid] = [int(g.call(fn, c, 0).split()[0], 16) for c in range(256)]
json.dump(out, open(f'{JJP_SCR}/fixw/wtab.json', 'w'))
print({k: v[:16] for k, v in out.items()})
g.close()
