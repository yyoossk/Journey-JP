import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom,t=sys.argv[1],sys.argv[2]
g=GBA(rom); g.load_state(f'{JJP_SCR}/v104/v101_bt.ss'); g.run(30)
g.press('down'); g.run(10); g.press('right'); g.run(10); g.press('A')
for i in range(6): g.run(60); g.press('A')
g.run(200); g.shot(f'{JJP_SCR}/jpb/r%s_0.png'%t)
g.save_state(f'{JJP_SCR}/jpb/r%s_ow.ss'%t)
# walk in grass until battle (detect via screenshot change? just walk and check every step)
import hashlib
dirs=['up','down']*1
for n in range(120):
    k='left' if (n//4)%2==0 else 'right'
    g.hold(k); g.run(16); g.hold('none'); g.run(2)
    if n%10==9: g.shot(f'{JJP_SCR}/jpb/r%s_w%d.png'%(t,n))
g.run(300); g.shot(f'{JJP_SCR}/jpb/r%s_1.png'%t)
g.save_state(f'{JJP_SCR}/jpb/r%s_after.ss'%t)
