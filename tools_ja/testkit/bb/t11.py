import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/bb/party_sub.ss') if len(sys.argv)<3 or sys.argv[2]!='E' else None
shots=[]
def s():
    f='s/t11_%02d.png'%len(shots); g.shot(f); shots.append(f)
for i in range(4): g.press('down',6,14); g.run(6)
g.press('a',6,30); g.run(120); s()
g.save_state(f'{JJP_SCR}/bb/editor.ss')
for k in sys.argv[2:]:
    g.press(k,6,20); g.run(40); s()
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t11.png')
