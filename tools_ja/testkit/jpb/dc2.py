import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os,struct;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness');sys.path.insert(0,f'{JJP_TK}/v104');sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from gba import GBA
import tele,charmap
_r=GBA.read
GBA.read=lambda self,a,n: _r(self,a,n,tmp=f'{JJP_SCR}/jpb/_d%d.bin'%os.getpid())
rom=sys.argv[1]
tele.ROM=rom; tele.EVP=0x2000074; tele.SBP=0x3002780; home=f'{JJP_SCR}/v104/v101_home.ss'
g=GBA(rom); g.load_state(f'{JJP_SCR}/v104/a_dep.ss'); s=g.r32(tele.SBP); reg=g.read(s+0x3000,0x150)
g.load_state(home); s=g.r32(tele.SBP)
for i,b in enumerate(reg): g.w8(s+0x3000+i,b)
mon=reg[0x24:0x24+80]
for i,b in enumerate(mon): g.w8(s+0x30B0+i,b)
tele.tele(g,37,34,40,29)
g.hold('up'); g.run(6); g.hold('none'); g.run(20)
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
g.press('A'); g.run(90); g.press('A'); g.run(90)
g.save_state(f'{JJP_TK}/jpb%s_two.ss'%sys.argv[2]) if len(sys.argv)<4 else None
ram=g.read(0x2000000,0x40000)
k=charmap.enc('ひきは おたがいより')
i=ram.find(k)
while i>=0:
    print(hex(0x2000000+i), ram[i-16:i+8].hex()); i=ram.find(k,i+1)
