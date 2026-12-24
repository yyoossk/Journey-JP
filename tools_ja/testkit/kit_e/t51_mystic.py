# #51 しんぴのチケット：カントーの 151 ひきを「つかまえた」に して、タマムシマンション 3F の デザイナーに 話す
#   → しょうじょう → マップに もどって チケット（0x2D9）・0x2A8・0x84A。もう 一度 話しても 2 まいめは ない
#   NODEX=1 なら 全国ずかん（0x840）を けして「ぜんこく ずかんに なったら」
from f import *
import struct, os
m = M('mewtwo', ('ke',), 'mys' + os.environ.get('NODEX', ''))
t = 'ke'
sb = m.sb1(t)
for k in range(1025):
    a = sb + 0x360D + k // 8
    m.G[t].w8(a, m.G[t].r8(a) | (1 << (k % 8)))
if os.environ.get('NODEX'): m.setflag(0x840, 0)
m.warp(44, 9, 3, 9)
m.keys('W60 U W20 . A W60 . A W60 . A W200 . A W100 . B W200 .')
for i in range(8):
    m.keys('A W90 .')
def chk():
    m.script(b'\x47' + struct.pack('<HH', 0x2D9, 1) + b'\x19' + struct.pack('<HH', 0x4001, 0x800D)); m.run(30)
    return m.getvar(t, 0x4001), m.getflag(t, 0x2A8), m.getflag(t, 0x84A), m.getvar(t, 0x4000)
print('1 かいめ', chk(), m.in_ow(t))
m.keys('B W30 B W30')
m.keys('U W20 A W60 . A W60 . A W200 . A W100 . B W200 .')
for i in range(6):
    m.keys('A W90 .')
print('2 かいめ', chk())
m.flush('t51_mystic' + os.environ.get('NODEX', ''), 5)
