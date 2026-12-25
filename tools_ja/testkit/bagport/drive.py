import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, json
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
# usage: drive.py rom ss outprefix "seq"   seq: comma list: key | key*n | w<frames> | s<name> (shot) | save:<path>
rom, ss, pre, seq = sys.argv[1:5]
g = GBA(rom); g.load_state(ss); g.run(20)
import os
KEY = 0xA1CF
for spec in os.environ.get('ITEMS', '').split(';'):
    if not spec: continue
    addr, ids = spec.split(':')
    a = int(addr, 16)
    for k, it in enumerate(ids.split('/')):
        g.w16(a + 4 * k, int(it)); g.w16(a + 4 * k + 2, 5 ^ KEY)
for tok in seq.split(','):
    tok = tok.strip()
    if not tok: continue
    if tok.startswith('w'): g.run(int(tok[1:])); continue
    if tok.startswith('s:'): g.shot('%s_%s.png' % (pre, tok[2:])); continue
    if tok.startswith('save:'): g.save_state(tok[5:]); continue
    k, _, n = tok.partition('*')
    for _ in range(int(n or 1)):
        g.press(k, 4, 12); g.run(8)
g.close()
