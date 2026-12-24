# サトシ（トレーナー 673、クラス「ポケモンマスター」0x52F7D8）の 戦闘の はじめを 画面で 確かめる
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f import *
rom = romd('jp')
a = rom.find(b'\x5c\x20\x00\xa1\x02')   # シロガネやまの サトシ（0x308223 の 5C 24 は つかわれない エメラルドの のこり）
assert a > 0
m = M('home', ('jp',), 'ash')
setteam(m)
m.warp(37, 12, 10, 10, wait=200); m.keys('B B')
m.script(b'\x05' + struct.pack('<I', 0x08000000 + a), press=True)
for k in range(30):
    m.keys('A'); m.shot()
m.flush('e_ash', cols=4); m.close()
