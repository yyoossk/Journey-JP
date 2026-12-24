# 道場が いままでどおり（MODE 0）：あいては レベル100 の 3〜1 下、3 びき
from k import *
m = M('dojo_ac', ('jp',), 'dojochk')
m.script(b'\x25' + struct.pack('<H', 0x2AD) + b'\x27')
m.run(500)
print('mode', m.G['jp'].r8(MODE), 'enemy', [(m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58)[0x54]) for s in range(3)])
