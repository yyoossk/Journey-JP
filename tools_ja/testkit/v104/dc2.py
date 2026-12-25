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
else: st=f'{JJP_SCR}/v104/v104_home.ss'
g=GBA(tele.ROM); g.load_state(st)
P=0x2005564 if ver=='a' else 0x2036130
mon=open(f'{JJP_SCR}/v104/mon_%s.bin'%ver,'rb').read()
for slot in (1,2):
    for i,bb in enumerate(mon): g.w8(P+100*slot+i,bb)
tele.tele(g,59,0,2,4)
n=0
def shot():
    global n; g.shot(f'{JJP_TK}/v104%s_q%02d.png'%(ver,n)); n+=1
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
for dep in range(2):
    g.press('A'); g.run(60); shot()
    for i in range(4): g.press('A'); g.run(60); shot()
    # party menu: choose slot (dep+1 -> pick 2nd mon each time to keep Mewtwo?) 
    g.press('DOWN'); g.run(20); g.press('A'); g.run(60); shot()
    for i in range(6): g.press('A'); g.run(60); shot()
    g.press('B'); g.run(60); g.press('B'); g.run(60)
g.save_state(f'{JJP_TK}/v104%s_dep.ss'%ver)
tele.tele  # walk out: door at (4,7)
g.hold('right'); g.run(16); g.hold('right'); g.run(16); g.hold('none'); g.run(10)
for k in range(5): g.hold('down'); g.run(16); g.hold('none'); g.run(4)
g.run(200); shot()
sb=g.r32(tele.SBP); print('loc out',g.read(sb,8).hex())
g.save_state(f'{JJP_TK}/v104%s_out.ss'%ver)
