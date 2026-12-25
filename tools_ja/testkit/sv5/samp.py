import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys,collections
sys.path.insert(0,f'{JJP_TK}/sv5/dis'); from lib import *
import bisect
d=V4()
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(sys.argv[1])
keys=sys.argv[2].split(',') if len(sys.argv)>2 else []
c=collections.Counter()
for k in keys: g.press(k,4,0)
for i in range(1500):
    g.bp(0,1997,f'{JJP_SCR}/sv5/_s.txt'); p=g.pc()
    if 0x8000000<=p<0x9000000:
        f=d.fs[bisect.bisect_right(d.fs,p)-1]; c[f]+=1
for f,n in c.most_common(40): print(hex(f),n)
