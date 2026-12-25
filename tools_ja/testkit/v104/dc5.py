import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness');sys.path.insert(0,f'{JJP_TK}/v104')
from gba import GBA
import tele
ver=sys.argv[1]; two=sys.argv[2]=='2'
if ver=='a':
    tele.ROM=f'{JJP_ROOT}/roms/journey.gba'; tele.EVP=0x2000074; tele.SBP=0x3002780; home=f'{JJP_SCR}/v104/v101_home.ss'
else: home=f'{JJP_SCR}/v104/v104_home.ss'
g=GBA(tele.ROM); g.load_state(f'{JJP_TK}/v104%s_dep.ss'%ver); s=g.r32(tele.SBP); reg=g.read(s+0x3000,0x150)
g.load_state(home); s=g.r32(tele.SBP)
for i,b in enumerate(reg): g.w8(s+0x3000+i,b)
if two:
    mon=reg[0x24:0x24+80]
    for i,b in enumerate(mon): g.w8(s+0x30B0+i,b)
if len(sys.argv)>3:
    g.w32(s+0x313C,0x12345678)
    P=0x2005564 if ver=='a' else 0x2036130
    for i in range(100): g.w8(P+500+i,0)
tele.tele(g,37,34,40,29)
g.hold('up'); g.run(6); g.hold('none'); g.run(20)
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
for i in range(16):
    g.shot(f'{JJP_TK}/v104%s%d_e%02d.png'%(ver,two,i)); g.press('A'); g.run(90)
