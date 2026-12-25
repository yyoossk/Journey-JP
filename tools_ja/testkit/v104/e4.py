import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness');sys.path.insert(0,f'{JJP_TK}/v104')
from gba import GBA
import tele
ver=sys.argv[1]
if ver=='a':
    tele.ROM=f'{JJP_ROOT}/roms/journey.gba'; tele.EVP=0x2000074; tele.SBP=0x3002780; st=f'{JJP_SCR}/v104/v101_home.ss'
else:
    st=f'{JJP_SCR}/v104/v104_home.ss'
g=GBA(tele.ROM); g.load_state(st)
ew=g.read(0x2000000,0x40000)
c=[o for o in range(0,0x40000-600,4) if all(ew[o+100*i+0x54]==100 for i in range(6)) and all(ew[o+100*i+0x58]>0 for i in range(6))]
print('party cands',[hex(0x2000000+o) for o in c])
tele.tele(g,47,0,4,5)
g.shot(f'{JJP_TK}/v104%s_e0.png'%ver)
for k in range(4):
    g.hold('up'); g.run(16); g.hold('none'); g.run(4)
g.run(300); g.shot(f'{JJP_TK}/v104%s_e1.png'%ver)
sb=g.r32(tele.SBP); print('loc after up',g.read(sb,8).hex())
g.save_state(f'{JJP_TK}/v104%s_e4door.ss'%ver)
P=0x2000000+c[-1]
g.w16(P+0x56,1)
for i in range(1,6): g.w16(P+100*i+0x56,0)
for k in range(8):
    g.hold('up'); g.run(16); g.hold('none'); g.run(4)
g.shot(f'{JJP_TK}/v104%s_e2.png'%ver)
g.press('A'); g.run(60)
for i in range(150):
    g.press('A',4,20); g.run(10)
for i in range(80):
    g.run(60)
    if i%8==0: g.shot(f'{JJP_TK}/v104%s_l%02d.png'%(ver,i))
    if i%10==9: g.press('A')
sb=g.r32(tele.SBP); print('loc end',g.read(sb,8).hex())
