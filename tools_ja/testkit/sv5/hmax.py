import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/sv5')
from boot import *
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
lo=0x2019418+0x16000; hi=0x2035518
g.watch(lo,hi)
mx=0
for i in range(int(sys.argv[3])):
    for k in sys.argv[4].split(','): g.press(k); g.run(30)
    g.wlog(f'{JJP_SCR}/sv5/_hm.txt')
    for l in open(f'{JJP_SCR}/sv5/_hm.txt'):
        p=l.split()
        a=int(p[1],16)
        if a>mx and int(p[0],16)>=0x8000000 and p[0] not in ('08001F1E','08001F18','08001F14','08001F10') and a<0x2035518: mx=a; pc=p[0]
print(hex(mx), hex(mx-0x2019418) if mx else 0, pc if mx else '')
g.shot(f'{JJP_SCR}/sv5/hm.png')
