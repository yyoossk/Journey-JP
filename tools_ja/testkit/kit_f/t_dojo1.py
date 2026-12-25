# Survival Dojo を ふつうに 動かして、たたかいの 前の 入れ物（0x0203C058）を 出す
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m = M('map_saf48_2', ('base',), 'dojo1')
ev = F.map_events(m, 'base')['objs'][0]; print(ev)
m.warp(48, 2, ev['x'], ev['y'] + 1, wait=150)
g = m.G['base']; g.press('up', 3, 10); g.run(20)
m.keys('A W60 A W60 A W60 . A W60 . A W60 .')   # 話す → Challenge
m.keys('A W80 . A W80 . A W80 .')
m.keys('A W80 . A W80 . A W80 . A W80 .')
open(f'{JJP_SCR}/kitf/dojo_struct.bin', 'wb').write(m.rd('base', DOJO, 0x1AC))
m.flush('dojo1', 3)
