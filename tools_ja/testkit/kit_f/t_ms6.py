# オーキド：151 の しょうごうで しょうぶ
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from k import *
import kit_f
m = M('home', ('jp',), 'ms6')
F.setteam(m)
m.setflag(0x82C)
for f in kit_f.M_FLAGS[1:]: m.setflag(f)
m.warp(38, 3, 6, 5, wait=200)
print([(o['x'], o['y'], o['lid']) for o in F.objs_live(m, 'jp')])
m.keys('HU3 W20 . HU3 W20 A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . A W60 .')
m.keys('A W60 . A W60 . A W60 .')
m.run(200); m.keys('.')
F.battle_loop(m, 'jp', 'ms6b', every=20)
for i in range(30): m.keys('A W50')
m.keys('.')
print('oak flag', m.getflag('jp', kit_f.M_FLAGS[0]), m.loc())
m.flush('ms6', 4)
