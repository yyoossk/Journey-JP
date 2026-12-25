import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/sv5')
from boot import *
from collections import Counter
c=Counter()
def run(g,keys,n):
    for i in range(n):
        for k in keys: g.press(k); g.run(30)
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba',sav=f'{JJP_SCR}/sv5/w.sav'); g.watch(0x203DB60,0x203FFF0)
g.run(400); run(g,['A'],14); run(g,['B'],10)
g.press('START'); g.run(60); g.press('A'); g.run(200); run(g,['B'],5)
g.wlog(f'{JJP_SCR}/sv5/wt1.txt'); g.close()
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(f'{JJP_SCR}/v104/lor_talk.ss'); g.watch(0x203DB60,0x203FFF0)
run(g,['A'],80); g.wlog(f'{JJP_SCR}/sv5/wt2.txt')
for f in ('wt1','wt2'):
    for l in open(f'{JJP_TK}/sv5%s.txt'%f):
        p=l.split(); c[(p[0],p[1][:6])]+=1
print(c.most_common(20))
