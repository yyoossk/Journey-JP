import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
EN=f'{JJP_ROOT}/roms/journey_v104.gba'; JP=f'{JJP_SCR}/jp104_a.gba'
sav=sys.argv[1]; tag=sys.argv[2]
for nm,rom in (('en',EN),('jp',JP)):
    g=GBA(rom,sav)
    g.run(600)
    for i in range(12):
        g.press('A',6,60); g.run(60)
        g.shot(f'{JJP_SCR}/pb/%s_%s_%02d.png'%(tag,nm,i))
    g.run(200)
    g.save_state(f'{JJP_SCR}/pb/%s_%s.ss'%(tag,nm))
    sb=g.r32(0x30054dc); print(nm, g.read(sb,8).hex())
    g.close()
