# オーキドの しょうぶ（トレーナー 397）：Journey の レベル スケーリングで 何レベルに なるか・はじまり／おわり
#   KITF_ROM=work/scratch/kv.gba python3 -I t_oak_lv.py [てもちの レベル（100）] [せっていの トレーナーの スケーリング を かえない]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from k import *
import kit_f
LV = int(sys.argv[1]) if len(sys.argv) > 1 else 100
m = M('home', ('jp',), 'oaklv%d' % LV)
setteam_lv(m, LV)
m.setflag(0x82C)
for f in kit_f.M_FLAGS[1:]: m.setflag(f)
m.setflag(kit_f.M_FLAGS[0], 0)
m.warp(38, 3, 6, 5, wait=200)
m.keys('HU3 W20 . HU3 W20 A W60 . A W60 . A W60 . A W60 .')
g = m.G['jp']
EP = 0x02036130 + 600
lv = None
for k in range(40):
    g.press('a', 6, 20); g.run(40)
    if not m.in_ow('jp') and g.r16(F.V['jp']['bmons']):
        break
m.shot()
g.run(200)
lv = [(struct.unpack_from('<H', m.rd('jp', EP + 100 * s, 100), 0x20)[0] and 0, m.rd('jp', EP + 100 * s, 100)[0x54]) for s in range(6)]
print('てもち Lv', LV, 'あいての レベル', [x[1] for x in lv])
F.battle_loop(m, 'jp', 'oaklv%db' % LV, every=25)
for i in range(30): m.keys('A W50')
m.keys('.')
print('おわり', m.loc(), 'グランドマスター', m.getflag('jp', kit_f.M_FLAGS[0]), 'てもち', g.r8(0x0203611C))
m.flush('oaklv%d' % LV, 4)
