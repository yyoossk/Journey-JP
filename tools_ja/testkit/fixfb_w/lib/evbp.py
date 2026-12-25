import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *
sp=int(sys.argv[1])
j=J(f'{JJP_SCR}/fixfb_w/ft/pt%d.ss'%sp); additem(j,213,3); j.run(200)
for k in ['start','down','a']: j.press(k,60 if k!='a' else 80)
for k in ['right']*5: j.press(k,40)
j.press('a',40); j.press('a',40); j.save(f'{JJP_SCR}/fixfb_w/_pre%d.ss'%sp)
for at in (0x81efad6,0x81efada,0x81efae4):
    j.load(f'{JJP_SCR}/fixfb_w/_pre%d.ss'%sp); j.g.hold('a')
    h=j.g.bp(at,40000000,f'{JJP_SCR}/fixfb_w/_bp.txt'); j.g.hold('none')
    print(sp,hex(at),h,open(f'{JJP_SCR}/fixfb_w/_bp.txt').read().strip())
