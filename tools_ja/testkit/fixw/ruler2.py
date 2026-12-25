"""python3 ruler2.py in out abil=STR move=STR item=STR  （ミュウツーの とくせい 46 と 全わざ・全道具の説明を その文に）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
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
