import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/play104_c/ss/r19b.jp.ss')
BM=0x02002D4C
sb1=g.r32(0x030054DC)
if sys.argv[2]=='on': g.w8(sb1+0x130D,g.r8(sb1+0x130D)|0x80)
e=BM+0x8C
g.w16(e+0x2A,1)
for m in range(4): g.w16(BM+0xC+2*m,33)
sp=g.r16(e)
for k in range(80):
    g.press('a',6,20); g.run(15)
    if g.r16(e)!=sp and g.r16(e)!=0:
        g.run(200); break
o=e
print(hex(g.r16(o)),[g.r8(o+0x22+i) for i in range(3)],[g.r16(o+0xC+2*i) for i in range(4)])
MI=None
