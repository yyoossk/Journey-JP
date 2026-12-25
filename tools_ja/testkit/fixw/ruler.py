import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from charmap import enc
d = bytearray(open(sys.argv[1], 'rb').read())
L = 'あいうえおかきくけこさしすせそたちつてとなにぬねの'
def put(s):
    global pos
    b = enc(s) + b'\xff'; o = pos; d[o:o + len(b)] = b; pos += len(b); return 0x08000000 + o
pos = 0x1FFA000
r3 = put(L + r'\n' + L[::-1] + r'\n' + L)
r2 = put(L + r'\n' + L[::-1])
r1 = put(L)
for i in range(984): struct.pack_into('<I', d, 0x8C8538 - 8 + 0x30 * i, r3)
for i in range(1, 949): struct.pack_into('<I', d, 0x96F6C4 + 0x40 * i, r2)
for i in range(1, 320): struct.pack_into('<I', d, 0xF70EC8 - 0x1C + 0x1C * i + 0x14, r1)
for i in range(48): struct.pack_into('<I', d, 0x573F20 + 12 * i + 4, r2)
open(sys.argv[2], 'wb').write(d)
