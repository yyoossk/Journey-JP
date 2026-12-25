import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *
j=J(f'{JJP_SCR}/fixfb_w/ft/dc4.ss'); j.setvar(0x4020,30000)
for it in range(4000):
    j.step('left' if (it//4)%2 else 'right')
    if not j.ow():
        for k in range(20):
            j.press('a',40)
            if j.ow(): break
    if it%500==499:
        j.save(f'{JJP_SCR}/fixfb_w/ft/egg_w.ss'); print(it,flush=True)
j.walkto((40,28)); j.face('up'); fs=[]
for i in range(14): j.press('a',50); fs.append(j.shot('egg_%02d'%i))
sheet(fs,f'{JJP_SCR}/fixfb_w/s/_egg.png'); j.save(f'{JJP_SCR}/fixfb_w/ft/egg.ss')
