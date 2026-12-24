"""python3 wf.py IN OUT side [maxsteps] : 左手法で歩いて side(W/E/N/S) のはしのマップへ（当たり判定が読めない所用）"""
import sys
from duo import *
d = Duo(sys.argv[1]); side = sys.argv[3]; mx = int(sys.argv[4]) if len(sys.argv) > 4 else 600
order = ['up', 'right', 'down', 'left']
goal = dict(N='up', E='right', S='down', W='left')[side]
L0 = d.loc(1); h = order.index(goal)
def mv(dn):
    p = d.pos(1)
    d.step(dn); d.settle()
    if d.pos(0) != d.pos(1) and d.loc(0) == d.loc(1): d._follow(0, d.pos(1))
    return d.pos(1) != p or d.loc(1) != L0
# まず goal へまっすぐ。ぶつかったら 左手法
for it in range(mx):
    if d.loc(1) != L0: break
    if mv(order[h]): 
        # 左手（goal 方向へ向きなおす）
        if order[h] != goal:
            h2 = (h - 1) % 4
            if mv(order[h2]): h = h2
        continue
    h = (h + 1) % 4
    if it % 50 == 0: print(it, d.pos(1), flush=True)
d.run(100)
if d.loc(0) != d.loc(1):
    g = d.G[0]; g.hold(goal); g.run(30); g.hold('none'); g.run(60)
print('end', d.loc(0), d.pos(0), d.loc(1), d.pos(1))
d.snap('wf_' + sys.argv[2]); d.save(sys.argv[2])
