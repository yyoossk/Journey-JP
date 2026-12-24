"""python3 ruler2.py in out abil=STR move=STR item=STR  （ミュウツーの とくせい 46 と 全わざ・全道具の説明を その文に）"""
import sys, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from charmap import enc
d = bytearray(open(sys.argv[1], 'rb').read())
pos = 0x1FFA000
def put(s):
    global pos
    b = enc(s) + b'\xff'; o = pos; d[o:o + len(b)] = b; pos += len(b); return 0x08000000 + o
for a in sys.argv[3:]:
    k, s = a.split('=', 1); p = put(s)
    if k == 'abil':
        for i in range(1, 320): struct.pack_into('<I', d, 0xF70EC8 - 0x1C + 0x1C * i + 0x14, p)
    if k == 'move':
        for i in range(1, 949): struct.pack_into('<I', d, 0x96F6C4 + 0x40 * i, p)
    if k == 'item':
        for i in range(984): struct.pack_into('<I', d, 0x8C8538 - 8 + 0x30 * i, p)
    if k == 'cont':
        for i in range(48): struct.pack_into('<I', d, 0x573F20 + 12 * i + 4, p)
open(sys.argv[2], 'wb').write(d)
