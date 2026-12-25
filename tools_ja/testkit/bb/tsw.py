import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/play104_c/ss/r19b.jp.ss')
sb1=g.r32(0x030054DC); v=g.r8(sb1+0x130D); g.w8(sb1+0x130D,(v|0x80) if sys.argv[2]=='on' else v&0x7f)
BM=0x02002D4C
# wait for action menu
shots=[]
def s():
    f='s/sw_%02d.png'%len(shots); g.shot(f); shots.append(f)
for i in range(12): g.press('a',6,20); g.run(20)
for i in range(30):
    g.run(30)
s()
g.press('b',6,20); g.run(30); s()
g.press('down',6,20); g.run(20); g.press('a',6,30); g.run(90); s()
g.press('down',6,20); g.run(10); g.press('down',6,20); g.run(10); g.press('a',6,30); g.run(40); s()
g.press('a',6,30); g.run(300); s()
for i in range(6): g.run(60)
s()
o=BM
print(hex(g.r16(o)),[g.r8(o+0x22+i) for i in range(2)],[g.r16(o+0xC+2*i) for i in range(2)])
im=Image.new('RGB',(240*len(shots),160))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*i,0))
im.save('s/sw.png')
