# #51 クチバの ふなのり（0x8395762）：しんぴのチケット・オーロラチケットで へそのいわ・たんじょうのしま へ
#   WHICH=navel（しんぴ だけ）／birth（オーロラ だけ。kit_e の わたす スクリプトで もらう）
from f import *
import struct, os
which = os.environ.get('WHICH', 'navel')
AURORA_GIVE = int(os.environ.get('AURORA_GIVE', '3C791C'), 16)   # kit_e の オーロラチケットを わたす スクリプト（ビルドごとに かわる）
m = M('mewtwo', ('ke',), 'ferry_' + which)
t = 'ke'
m.setvar(0x4076, 7); m.setflag(0x82C, 1)
m.warp(37, 5, 23, 32)
if which == 'navel':
    m.additem(0x2D9, 1); m.setflag(0x84A, 1)
else:
    m.script(b'\x04' + struct.pack('<I', 0x8000000 + AURORA_GIVE))
    m.keys('W60 . A W60 . A W60 . A W60 . A W60 . A W200 . A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . A W60 .')
    print('オーロラ', m.getflag(t, 0x2A7), m.getflag(t, 0x84B))
    m.script(b'\x04' + struct.pack('<I', 0x8000000 + AURORA_GIVE))
    m.keys('W60 . A W60 . B W30')
m.script(b'\x05' + struct.pack('<I', 0x8395762))
m.keys('W60 . A W60 . A W60 . A W60 . A W60 .')
m.keys('D W20 . A W60 . A W60 . A W60 . A W600 . A W300 . W300 .')
print('いま', m.loc())
m.flush('t51_ferry_' + which, 5)
