# あいての HP の 数字（kit_d #27）：あいてが メガシンカ する とき。オーキドの しょうぶの はじめに
# あいての 1 ぴきめを フシギバナ（フシギバナイト）に かえる（てもちが つくられた すぐ あと、gBattleMons の まえ）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from k import *
import kit_f
SP, IT = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (3, 292)   # フシギバナ・フシギバナイト
m = M('home', ('jp',), 'hpmega')
setteam_lv(m, 100)
m.setflag(0x82C)
for f in kit_f.M_FLAGS[1:]: m.setflag(f)
m.setflag(kit_f.M_FLAGS[0], 0)
m.warp(38, 3, 6, 5, wait=200)
m.keys('HU3 W20 HU3 W20 A W60 A W60 A W60 A W60')
g = m.G['jp']
EP = 0x02036130 + 600
p0 = g.r32(EP)
done = False
for k in range(3000):
    if k % 40 == 0: g.press('a', 6, 20)
    g.run(2)
    if not m.in_ow('jp') and g.r32(EP) != p0 and g.r16(F.V['jp']['bmons'] + 0x8c) == 0 or (not m.in_ow('jp') and g.r32(EP) != p0 and not done):
        lv = m.rd('jp', EP, 100)[0x54]
        b = bytearray(F.mkmon(m, 'jp', 0, SP, [202, 76, 89, 188], IT, lvl=lv, pers=0x1234))
        b[4:8] = m.rd('jp', EP + 4, 4)          # あいての OT
        bb = F.mkmon(m, 'jp', 0, SP, [202, 76, 89, 188], IT, lvl=lv, pers=0x1234)
        for i in range(0, 100, 4): g.w32(EP + i, struct.unpack_from('<I', bb, i)[0])
        done = True
        break
print('かえた', done, 'k', k)
shots = []
for k in range(60):
    g.press('a', 6, 20); g.run(40)
    b1 = F.V['jp']['bmons'] + 0x8c
    if k % 2 == 0 and k >= 18: m.shot()
    if k == 34: break
print('あいて', g.r16(F.V['jp']['bmons'] + 0x8c), 'HP', g.r16(F.V['jp']['bmons'] + 0x8c + 0x28), '/', g.r16(F.V['jp']['bmons'] + 0x8c + 0x2C))
m.flush('hpmega', 4)
