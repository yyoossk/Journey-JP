# Survival Dojo の 特殊命令を スクリプトから じかに 呼んで、入れ物を 出す
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
import struct
m = M('map_saf48_2', ('base',), 'dojo3')
sp = lambda n: b'\x25' + struct.pack('<H', n)
setv = lambda v, x: b'\x16' + struct.pack('<HH', v, x)
setptr = lambda val, addr: b'\x11' + bytes([val]) + struct.pack('<I', addr)
body = (setv(0x8008, 0) + sp(0x2A9) + setptr(1, 0x0203C2A0) + setptr(2, 0x0203C2A1) + setptr(3, 0x0203C2A2)
        + b'\x19' + struct.pack('<HH', 0x8004, 0x8008) + sp(0x2AB) + sp(0x2B2) + sp(0x2AC))
m.script(body)
m.run(120)
open(f'{JJP_SCR}/kitf/dojo_ac.bin', 'wb').write(m.rd('base', DOJO, 0x1AC))
m.save('dojo_ac')
m.keys('.')
m.flush('dojo3', 2)
