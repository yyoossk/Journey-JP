# #47 ミュウ（サントアンヌごうの そと、Journey が 足した もの）：たたかった（0x850）→ 殿堂入りの スクリプト → 入ると 出る
#   ルギア・ホウオウ・デオキシスの「たたかった」（まけて 0x2F2 など だけ 立った とき）も けえるか
from f import *
import struct
m = M('mewtwo', ('ke',), 'mew')
t = 'ke'
m.setflag(0x851, 1); m.setvar(0x40FD, 1)
for f in (0x850, 0x2F2, 0x2F3, 0x2E4): m.setflag(f, 1)
m.warp(35, 4, 50, 6)
m.keys('W60 .')
print('まえ', [o for o in objs_live(m, t) if o['lid'] == 3], {hex(f): m.getflag(t, f) for f in (0x850, 0x2F2, 0x2F3, 0x2E4)})
m.script(b'\x04' + struct.pack('<I', 0x83E7929)); m.run(60)
print('殿堂入りの スクリプトの あと', {hex(f): m.getflag(t, f) for f in (0x850, 0x2F2, 0x2F3, 0x2E4)})
m.warp(35, 4, 50, 6)
m.keys('W60 .')
print('入りなおした あと', [o for o in objs_live(m, t) if o['lid'] == 3])
m.flush('t47_mew', 2)
