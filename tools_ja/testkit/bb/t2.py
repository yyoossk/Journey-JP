import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/play104_c/ss/r19b.jp.ss')
tag=sys.argv[2]
BM=0x02002D4C
g.w32(0x0203FF00,0x458); g.call(0x081E89D1,0x02036130,18,0x0203FF00); g.call(0x081EDDF1,0x02036130)
g.w16(BM,0x458); g.w16(BM+0x20,210)
for m in range(4): g.w16(BM+0xC+2*m,33)
e=BM+0x8C
ch=None; shots=[]
for k in range(140):
    if k==0: g.w16(e+0x2A,1)
    g.press('a',6,20); g.run(15)
    f='s/%s_%03d.png'%(tag,k); g.shot(f); shots.append(f)
    sp=g.r16(BM)
    if sp!=0x458 and ch is None: ch=k; print('changed at',k,hex(sp))
    if ch is not None and k>ch+12: break
print('species',hex(g.r16(BM)),'stats',[g.r16(BM+2+2*i) for i in range(5)],'types',g.r8(BM+0x22),g.r8(BM+0x23))
sel=shots[max(0,(ch or len(shots))-16):][:32]
im=Image.new('RGB',(240*4,160*((len(sel)+3)//4)))
for i,f in enumerate(sel): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/%s_grid.png'%tag)
