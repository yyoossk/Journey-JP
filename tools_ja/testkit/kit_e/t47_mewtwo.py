# #47 ミュウツーを たおす → 0x2BC（たたかった）・0x81（かくす）→ 殿堂入りの スクリプト（0x83E7929）→ 入りなおすと もどる
#   つかまえた ときは もどらない（ずかんの つかまえた フラグを 立てて 同じことを する）
from f import *
import struct, sys
caught = len(sys.argv) > 1 and sys.argv[1] == 'caught'
tag = 'mt_caught' if caught else 'mt'
m = M('mewtwo', ('ke',), tag)
t = 'ke'
def fl():
    return {hex(f): m.getflag(t, f) for f in (0x2BC, 0x81, 0x2BE, 0x82, 0x850, 0x2F2, 0x2F5)}
m.warp(35, 74, 7, 13)
m.keys('U W20 . A W200 .')
for i in range(40):
    m.keys('A W60')
    if m.in_ow(t): break
m.run(200); m.keys('B W60 B W60 .')
print('たおしたあと', fl(), m.loc())
sb = m.sb1(t)
if caught:
    a = sb + 0x360D + (150 - 1) // 8
    m.G[t].w8(a, m.G[t].r8(a) | (1 << ((150 - 1) % 8)))
# ほかの 伝説も「たたかった」に しておく（フリーザー・ミュウ・ルギア）
for f in (0x2BE, 0x82, 0x850, 0x2F2): m.setflag(f, 1)
m.script(b'\x04' + struct.pack('<I', 0x83E7929))
m.run(60)
print('殿堂入りの スクリプトの あと', fl())
m.warp(35, 74, 7, 16)
m.keys('W60 .')
print('入りなおした あと', fl(), [o for o in objs_live(m, t)])
m.flush('t47_' + tag, 4)
