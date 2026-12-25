import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, collections
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
import script_guard as SG
d = open(sys.argv[1], 'rb').read()
w = SG.walker(d)
grp = set(int(x) for x in sys.argv[2].split(','))
for a in sorted(w.ins):
    op = d[a]
    if op in (0x39, 0x3A, 0x3B, 0x3D, 0x3E, 0x3F, 0xC4, 0xD1, 0xE0, 0xD7):
        g, m = d[a + 1], d[a + 2]
        if g in grp: print('%07X %02X grp %d map %d root %X' % (a, op, g, m, w.block_root.get(a, 0)))
