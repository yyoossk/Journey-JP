# #45 クリア後に 20000円 足して マスターボールを 1 こ 買う → バッグに あるか（checkitem）・おかね
from f import *
import struct
m = M('mewtwo', ('ke',), 'mb_buy')
m.setflag(0x82C, 1)
m.warp(47, 0, 7, 6)
m.script(b'\x90' + struct.pack('<I', 20000)); m.run(30)
m.script(b'\x05' + struct.pack('<I', 0x83C043C))
m.keys('W60 A W60 A W90 A W60 A W60 . A W60 A W60 .')     # えらぶ → 1 こ → はい → 「まいど」
m.keys('B W30 B W30 B W30 B W60 .')
# checkitem マスターボール → VAR_RESULT を 0x4000（VAR_TEMP_0）へ
m.script(b'\x47' + struct.pack('<HH', 4, 1) + b'\x19' + struct.pack('<HH', 0x4000, 0x800D)); m.run(30)
print('マスターボール もっている:', m.getvar('ke', 0x4000))
m.flush('t45_buy', 3)
