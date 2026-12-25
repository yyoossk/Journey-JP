import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/play104_c/ss/r19b.jp.ss')
print('flags',hex(g.r32(0x02002924)))
BM=0x02002D4C
for b in range(4):
    o=BM+0x8C*b
    print(b,hex(g.r16(o)),'hp',g.r16(o+0x2A),g.r16(o+0x2E),'ab',g.r16(o+0x20))
EP=0x02036388
for i in range(6):
    print('enemy',i,g.call(0x081EC9AD,EP+100*i,11), g.call(0x081EC9AD,EP+100*i,57))
g.shot('s/t0.png')
