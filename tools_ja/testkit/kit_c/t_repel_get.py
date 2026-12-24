"""むげんスプレー（kit_c #20）を もらう 所の 確かめ（画面で 見る）。python3 t_repel_get.py oak|mom|mom_nodex|mom_again
   oak … オーキドの研究所の ずかんの あとの スクリプト（0x83A7D0C の call の 先）だけを 呼ぶ
   mom … 1かいの ママの スクリプト（0x83A6B45）を 呼ぶ（ずかんを もっている ステート）
   mom_nodex … ずかんの フラグ（0x829）を 消して ママ（わたさない はず）
   mom_again … 1 回 もらった あとに もう一度 ママ（わたさない はず）"""
from lib import *
import sys
mode = sys.argv[1]
m = M('home', ('jp',), 'rg_' + mode)
g = m.G['jp']
m.run(30)
d = F.romd('jp')

fs = []
print('ずかんの フラグ', m.getflag('jp', 0x829))
if mode == 'oak':
    p = struct.unpack_from('<I', d, 0x3A7D0D)[0]
    m.script(b'\x04' + struct.pack('<I', p), press=True)
elif mode.startswith('mom'):
    if mode == 'mom_nodex':
        m.setflag(0x829, 0)
    if mode == 'mom_again':
        m.script(b'\x44' + struct.pack('<HH', 1014, 1)); m.run(30); m.keys('B B')
    m.script(b'\x04' + struct.pack('<I', 0x83A6B45), press=True)
for i in range(16):
    fs += m.keys('W40 . A W20')
m.keys('B W30 B W30')
print(mode, '画面: /tmp/kc/rg_%s.png（もらったか・名前の窓）' % mode)
sheet([x[0] for x in fs], '/tmp/kc/rg_%s.png' % mode, 4)
