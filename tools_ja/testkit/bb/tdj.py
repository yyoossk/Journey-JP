import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/play104_c/ss/r19b.jp.ss')
BM=0x02002D4C; sb1=g.r32(0x030054DC); D=0x0203C058
orig=g.read(BM,0x8C)
for flag in (0,1):
  for dojo in ('none','camo','other','vs0'):
    for i,b in enumerate(orig): pass
    g.w8(BM+0x22,15); g.w8(BM+0x23,15)
    v=g.r8(sb1+0x130D); g.w8(sb1+0x130D,(v|0x80) if flag else v&0x7f)
    if dojo=='none': g.w16(D,0)
    else:
        g.w16(D,0x5356); g.w8(D+3,0 if dojo=='vs0' else 1); g.w8(D+2,3 if dojo=='camo' else 2)
    sp=g.call(0x08240BBD,BM)
    print('flag',flag,dojo,'types',g.r8(BM+0x22),g.r8(BM+0x23),'call',sp)
