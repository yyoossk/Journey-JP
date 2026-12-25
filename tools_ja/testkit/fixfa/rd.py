import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
g=G('jp','menu0'); g.run(30); g.keys('D D D w30')
a=g.rd(0x2000000,0x40000); b3=g.rd(0x3000000,0x8000)
g.keys('R w30')
b=g.rd(0x2000000,0x40000); c3=g.rd(0x3000000,0x8000)
print([ (hex(0x2000000+i),a[i],b[i]) for i in range(len(a)) if a[i]!=b[i]][:40])
print([ (hex(0x3000000+i),b3[i],c3[i]) for i in range(len(b3)) if b3[i]!=c3[i]][:20])
