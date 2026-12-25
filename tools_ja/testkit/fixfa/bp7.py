import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
for t in (0x82731C8,0x823F938,0x8275224):
    g=G('jp','team'); g.run(300); g.keys('S D A w60 RB w200 L w30')
    g.hold('start'); g.run(6); g.hold('none')
    print(hex(t),g.bp(t, 20000000, f'{JJP_SCR}/fixfa/b7.txt')); print(open(f'{JJP_SCR}/fixfa/b7.txt').read()[:600]); g.close()
