import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from gba import GBA
from charmap import enc
rom, st, nm, out = sys.argv[1:5]
g=GBA(rom); g.load_state(st)
b=enc(nm)+b'\xff'*10
for i in range(10): g.w8(0x2036130+100+8+i, b[i])
for k,n in (('down',20),('a',90),('down',20),('a',40),('a',10)):
    g.press(k,6,20); g.run(n)
for i in range(45):
    g.run(8)
    if i in (34,38,42): g.shot('%s_%d.png'%(out,i))
g.close()
