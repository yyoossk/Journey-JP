import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
fs=[]
for on in (0,1):
    g=G('jp','shop'); g.run(5)
    p=g.r32(0x3000AD8); print(hex(g.r32(p+0x16C)), hex(g.r8(p+0x175)))
    if on: g.w8(p+0x175, g.r8(p+0x175)|1)
    g.keys('A w60 A w60 A w120'); fs.append(g.sh('s4_%d'%on))
    g.hold('down'); g.run(200); g.hold('none'); g.run(30); fs.append(g.sh('s4b_%d'%on))
    g.close()
big(fs,f'{JJP_SCR}/fixfa/_s4.png',2,1)
