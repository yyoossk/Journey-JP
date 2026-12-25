import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30 A w200')
for pg in range(5):
    cnt=g.r16(0x4000008); sb=(cnt>>8)&0x1F; cb=(cnt>>2)&3
    m=g.rd(0x6000000+sb*0x800,0x800)
    used=sorted(set(struct.unpack_from('<H',m,2*i)[0]&0x3FF for i in range(0x400)))
    hi=[x for x in used if 0x160<=x<0x180]
    print('page',pg,'bg0cnt',hex(cnt),'tiles 160-17f used:',[hex(x) for x in hi], 'max',hex(max(used)))
    g.keys('R w60')
