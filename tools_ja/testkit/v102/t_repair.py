"""v1.0.1 までに BOX18 の 27〜30 ばんめに 書かれた 絵の データを、読みこみで 消すか：python3 t_repair.py [ROM]
  セーブの 31 区画（BOX18）に：6 ばんめ＝しるし（ことば 1）、27・29・30 ばんめ＝v1.0.1 の 絵の データ、28 ばんめ＝絵の データで ことば 1。
  Box21_LoadWrap（0x8221160 の 定数）を 呼んで、6・28 は のこり、27・29・30 は 0 に なれば OK"""
from common import *
rom = sys.argv[1] if len(sys.argv) > 1 else JJP_ROM
lw = struct.unpack_from('<I', open(rom, 'rb').read(), 0x221160)[0]
garb = bytes.fromhex('22222222222222222222222222222222222222222222222222222222333333330000000022222222'
                     '222222222222222222222222222222222222222222222222')
box = bytearray(0x780)
box[5 * 64:5 * 64 + 4] = b'\xbe\xba\xfe\xca'; box[5 * 64 + 0x12] = 1
for k in range(26, 30):
    box[k * 64:(k + 1) * 64] = garb
box[27 * 64 + 0x12] = 1
d = bytearray(b'\xff' * 0x20000)
d[0x1F000:0x1F004] = struct.pack('<I', 0xB39D); d[0x1F004:0x1F004 + 0x780] = box
sav = f'{DIR}/repair_{os.getpid()}.sav'
open(sav, 'wb').write(d)
g = GBA(rom, sav=sav); g.run(400)
g.call(lw, 0)
after = g.read(BOX18, 0x780)
g.close(); os.remove(sav)
keep = after[5 * 64:5 * 64 + 4] == b'\xbe\xba\xfe\xca' and after[27 * 64:28 * 64] == box[27 * 64:28 * 64]
gone = all(not any(after[k * 64:(k + 1) * 64]) for k in (26, 28, 29))
print('6・28 ばんめ', 'のこった' if keep else 'きえた', '／ 27・29・30 ばんめ', '消えた' if gone else 'のこった',
      'OK' if keep and gone else 'NG')
