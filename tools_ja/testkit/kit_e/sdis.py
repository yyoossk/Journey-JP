# スクリプトを 1 命令ずつ 並べて 出す（script_guard の 命令の表を使う）
#   python3 sdis.py ROM 開始(16進) [命令の数]
import sys, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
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
