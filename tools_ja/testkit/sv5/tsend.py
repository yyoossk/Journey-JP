import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tbx.sav'); g.load_state(f'{JJP_SCR}/sv5/n6.ss'); g.run(2)
st=g.r32(0x30054E0); P=0x2036130
cnt=lambda b:int(g.call(S['CountMonsInBox'],b).split()[0],16)
for p in range(30): g.call(S['SetBoxMonAt'],13,p,P)
g.w8(st,13)
r=g.call(0x81ebaa1,P); print('ret',r,'box',g.r16(0x200482c),'pos',g.r16(0x200482a),'c15',cnt(15))
for p in range(30): g.call(S['SetBoxMonAt'],21,p,P)
g.w8(st,21)
r=g.call(0x81ebaa1,P); print('ret',r,'box',g.r16(0x200482c),'pos',g.r16(0x200482a),'c0',cnt(0))
print('full?', g.call(S['Box21_BoxesFull']))
