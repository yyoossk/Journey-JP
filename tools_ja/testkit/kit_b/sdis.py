# スクリプトを 1 命令ずつ 並べて 出す（script_guard の 命令の表を使う）
#   python3 sdis.py ROM 開始(16進) [命令の数]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from script_guard import OPS
from charmap import dec
d = open(sys.argv[1], 'rb').read()
a = int(sys.argv[2], 16) & 0x1FFFFFF
n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
L = {'B': 1, 'H': 2, 'W': 4, 'P': 4, 'T': 4, 'M': 4, 'S': 4, 'N': 4, 'X': 4}
def txt(p):
    o = p & 0x1FFFFFF
    if o >= len(d): return '?'
    e = d.find(b'\xff', o)
    try: return dec(d[o:e])[:70]
    except Exception: return '?'
for _ in range(n):
    op = d[a]
    if op not in OPS:
        print('%07X  ?? %02X' % (a, op)); break
    name, args = OPS[op]
    if args is None:
        print("%07X  %s (可変)" % (a, name)); break
    o = a + 1; out = []
    for c in args:
        if c in 'BHW' :
            v = int.from_bytes(d[o:o + L[c]], 'little'); out.append('0x%X' % v)
        else:
            v = struct.unpack_from('<I', d, o)[0]
            out.append('%08X' % v + ('「%s」' % txt(v) if c == 'T' else ''))
        o += L[c]
    print('%07X  %s %s' % (a, name, ' '.join(out)))
    a = o
    if name in ('end', 'return') and len(sys.argv) <= 4: pass
