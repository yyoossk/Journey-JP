import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness');sys.path.insert(0,f'{JJP_TK}/v104')
from gba import GBA
import tele
ver=sys.argv[1]
if ver=='a': tele.ROM=f'{JJP_ROOT}/roms/journey.gba'; tele.SBP=0x3002780
g=GBA(tele.ROM); g.load_state(f'{JJP_TK}/v104%s_dep.ss'%ver)
def step(k,n=1):
    for _ in range(n): g.hold(k); g.run(16); g.hold('none'); g.run(30)
step('down',2); step('right',2); step('down',2); g.run(200)
step('right',5); g.hold('up'); g.run(5); g.hold('none'); g.run(20)
sb=g.r32(tele.SBP); print('loc',g.read(sb,8).hex())
for i in range(8):
    g.shot(f'{JJP_TK}/v104%s_m%d.png'%(ver,i)); g.press('A'); g.run(70)
