# スクリプトを 読む（script_guard.Walker.decode を使う。dynmultichoice・callnative の引数も）
#   python3 sd.py ROM 開始(16進) [命令の数]
import sys, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from script_guard import OPS, Walker
from charmap import dec
d = open(sys.argv[1], 'rb').read()
W = Walker(d)
a = int(sys.argv[2], 16) & 0x1FFFFFF
n = int(sys.argv[3]) if len(sys.argv) > 3 else 60
def txt(p):
    o = p & 0x1FFFFFF
    if o >= len(d): return '?'
    e = d.find(b'\xff', o)
    try: return dec(d[o:e])[:60].replace('\n', '/')
    except Exception: return '?'
for _ in range(n):
    ln, args, name = W.decode(a)
    if ln is None:
        print('%07X  ?? %s' % (a, args)); break
    raw = d[a:a + ln]
    extra = ''
    for o, k in args:
        v = struct.unpack_from('<I', d, o)[0]
        if k == 'T': extra += ' 「%s」' % txt(v)
    print('%07X  %-16s %s%s' % (a, name, raw[1:].hex(), extra))
    a += ln
