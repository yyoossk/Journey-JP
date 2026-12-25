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
tele.tele(g,37,34,40,29)
g.hold('up'); g.run(6); g.hold('none'); g.run(20)
g.hold('up'); g.run(16); g.hold('none'); g.run(20)
g.shot(f'{JJP_TK}/v104%s_d0.png'%ver); g.save_state(f'{JJP_TK}/v104%s_dc.ss'%ver)
for i in range(8):
    g.press('A'); g.run(60); g.shot(f'{JJP_TK}/v104%s_d%d.png'%(ver,i+1))
