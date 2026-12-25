import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
g=G(sys.argv[1],'shop'); g.run(30)
fs=[]
g.keys('A w60'); fs.append(g.sh('sh0'))
g.keys('A w60'); fs.append(g.sh('sh1'))
g.press('a',6,10)
if sys.argv[1]=='jp':
    print(g.bp(0x848ED10, 600000, f'{JJP_SCR}/fixfa/bsh.txt'), open(f'{JJP_SCR}/fixfa/bsh.txt').read()[:300])
g.run(120); fs.append(g.sh('sh2'))
g.keys('D*8 w10'); fs.append(g.sh('sh3'))
g.keys('D*8 w10'); fs.append(g.sh('sh4'))
big(fs,f'{JJP_SCR}/fixfa/_shop_%s.png'%sys.argv[1],5,1)
