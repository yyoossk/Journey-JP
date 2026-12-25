import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/v5u/jn_ng.ss'); g.run(30)
shots=[]
def s():
    f='s/t6_%02d.png'%len(shots); g.shot(f); shots.append(f)
for i in range(4): g.press('r',6,30); g.run(20)
s()
for i in range(9): g.press('down',6,14); g.run(6)
s()
g.press('right',6,20); g.run(20); s()
g.press('down',6,14); g.run(10); s()
g.press('down',6,14); g.run(10); s()
print('val', hex(g.r8(0x0200A7A8+0x1E+0x4D)), hex(g.r8(0x0200A7A8+0x1E+0x4C)))
g.press('a',6,30); g.run(60); s()
g.press('a',6,30); g.run(60); s()
for i in range(6): g.press('a',6,30); g.run(80)
s()
print('stash',hex(g.r8(0x0203FFF2)))
for i in range(200):
    g.run(30)
    sb1=g.r32(0x030054DC)
sb1=g.r32(0x030054DC)
print('flag byte',hex(g.r8(sb1+0x130D)), 'jrn63a', hex(g.r8(g.r32(0x03000AD8)+0x63A)))
s()
g.save_state(f'{JJP_SCR}/bb/ng_camo.ss')
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t6.png')
