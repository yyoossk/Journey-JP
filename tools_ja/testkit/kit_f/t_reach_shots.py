# マスタートレーナーの 近くへ ワープして 写真（t_reach.py で 話せる と 出た 立ち位置から）。
#   KITF_ROM=work/scratch/kv.gba python3 -I t_reach_shots.py [ポケモンの 番号 …|moved]  → work/scratch/kitf/shots/reach_*.png
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
import reach_ms as RM
J = json.load(open(os.path.join(RM.TOOLS, 'kit_f_master.json')))
W = RM.World(open(F.V['jp']['rom'], 'rb').read())
BY = RM.index(W.from_pallet())
want = [int(a) for a in sys.argv[1:] if a.isdigit()]
ps = [p for p in J['place'] if not want or p['sp'] in want]
m = M('home', ('jp',), 'reach')
m.setflag(0x82C)
for i, p in enumerate(ps):
    ob = [o for o in W.map(p['g'], p['n'])['objs'] if (o['x'], o['y']) == (p['x'], p['y']) and o['flag'] == RM.F_HIDE][0]
    t = RM.talk_from(BY, p['g'], p['n'], p['x'], p['y'], ob['elev'])
    tx, ty, how = t[0]
    m.load('home'); m.setflag(0x82C)                     # 毎回 ステートから（ワープの 看板が 前の マップに のこらない ように）
    m.warp(p['g'], p['n'], tx, ty, wait=150)
    m.shot('reach')
    print(p['sp'], p['map'], (p['x'], p['y']), 'から', (tx, ty), how, m.loc()['jp'])
    if (i + 1) % 12 == 0: m.flush('reach_%02d' % (i // 12), 4)
m.flush('reach_%02d' % (len(ps) // 12), 4)
