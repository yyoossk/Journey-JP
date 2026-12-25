import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
a=int(sys.argv[2],16)
g=G(sys.argv[1],'team'); g.run(300); g.keys('S A w120 A w120 R w60')
g.press('right',6,10)
print(hex(a),g.bp(a, 3000000, f'{JJP_SCR}/fixfa/b%x.txt'%a), open(f'{JJP_SCR}/fixfa/b%x.txt'%a).read())
