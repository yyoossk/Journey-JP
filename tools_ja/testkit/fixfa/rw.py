import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
g=G('en','team'); g.run(300); g.keys('S A w120 A w120 R w60')
open(f'{JJP_SCR}/fixfa/rw.txt','w').write('8A8D7A8 8A8D80E\n8A8D784 8A8D7A8\n8A8D810 8A8D850\n')
print(g.rwatch(f'{JJP_SCR}/fixfa/rw.txt'))
g.press('right',6,10); g.run(30)
print(g.rlog(f'{JJP_SCR}/fixfa/rl.txt'))
import collections
L=open(f'{JJP_SCR}/fixfa/rl.txt').read().split('\n'); print(L[:5]); 
c=collections.Counter(l.split()[0] if l else '' for l in L); print(c.most_common(10))
