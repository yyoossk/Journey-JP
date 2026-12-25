import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(sys.argv[5])
flag,dbl,tag=sys.argv[2],sys.argv[3],sys.argv[4]
sb1=g.r32(0x030054DC); v=g.r8(sb1+0x130D); g.w8(sb1+0x130D,(v|0x80) if flag=='on' else v&0x7f)
j=g.r32(0x03000AD8)
if dbl=='1': g.w8(j+0x172,1)
BM=0x02002D4C
g.hold('up'); g.run(40); g.hold('none')
inb=False
for i in range(200):
    g.press('a',6,20); g.run(20)
    if g.r16(BM) and g.r16(BM+0x2E): inb=True; break
g.run(300)
def info():
    return [(b,hex(g.r16(BM+0x8C*b)),[g.r8(BM+0x8C*b+0x22+i) for i in range(2)],[g.r16(BM+0x8C*b+0xC+2*i) for i in range(2)]) for b in range(4) if g.r16(BM+0x8C*b)]
print(tag,inb,hex(g.r32(0x02002924)),info())
shots=[]
for k in range(15):
    g.press('a',6,30); g.run(60); f='s/%s_%d.png'%(tag,k); g.shot(f); shots.append(f)
print(tag,'after',info())
g.save_state(f'{JJP_TK}/bb%s.ss'%tag)
im=Image.new('RGB',(240*5,480))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%5),160*(i//5)))
im.save('s/%s_grid.png'%tag)
