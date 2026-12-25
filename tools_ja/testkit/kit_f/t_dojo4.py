import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
import struct
m = M('dojo_ac', ('base',), 'dojo4')
sp = lambda n: b'\x25' + struct.pack('<H', n)
m.script(sp(0x2AD) + b'\x27')
for i in range(6):
    m.run(100); m.keys('.')
open(f'{JJP_SCR}/kitf/dojo_ad.bin', 'wb').write(m.rd('base', DOJO, 0x1AC))
m.save('dojo_inbattle')
m.flush('dojo4', 3)
