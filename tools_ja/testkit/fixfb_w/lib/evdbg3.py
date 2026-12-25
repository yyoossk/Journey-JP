import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *
sp=int(sys.argv[1]); rng=sys.argv[2:]
j=J(f'{JJP_SCR}/fixfb_w/ft/pt%d.ss'%sp); additem(j,213,3); j.run(200)
open(f'{JJP_SCR}/fixfb_w/_rw.txt','w').write('\n'.join(rng)+'\n')
j.g.rwatch(f'{JJP_SCR}/fixfb_w/_rw.txt')
for k in ['start','down','a']: j.press(k,60 if k!='a' else 80)
for k in ['right']*5: j.press(k,40)
j.press('a',40); j.press('a',40); j.press('a',60)
n=j.g.rlog(f'{JJP_SCR}/fixfb_w/_rl.txt'); print('reads',n); 
import collections; c=collections.Counter(l.split()[0]+' '+l.split()[1] for l in open(f'{JJP_SCR}/fixfb_w/_rl.txt'))
print(c.most_common(30))
