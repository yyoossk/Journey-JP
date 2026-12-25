import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/play104_c/ss/after_lance.jp.ss'); g.run(30)
j=g.r32(0x03000AD8); print('175',hex(g.r8(j+0x175)))
g.w8(j+0x175,g.r8(j+0x175)|2)
shots=[]
def s():
    f='s/t9_%02d.png'%len(shots); g.shot(f); shots.append(f)
s()
g.press('start',6,30); g.run(30); s()
open(f'{JJP_SCR}/bb/_ok','w')
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t9.png'); g.save_state(f'{JJP_SCR}/bb/menu.ss')
