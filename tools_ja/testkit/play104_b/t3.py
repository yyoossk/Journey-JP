from duo import *
d=Duo('sf0')
objs,bgs,warps=events(d)
for o in objs:
    if o['k'] not in (5,6,7,8): continue
    prev,W,H=reach(d); wt=d.warptiles(1)
    c=min([c for c in prev if c not in wt],key=lambda c: abs(c[0]-o['x'])+abs(c[1]-o['y']))
    print('k',o['k'],o['x'],o['y'],'c',c, d.walkto(c,maxsteps=400), d.loc(1), d.pos(1))
    lo=live_objs(d); print(lo)
    if o['lid'] in lo:
        x,y=lo[o['lid']]; print('appr',approach(d,x,y,lid=o['lid']), d.loc(1), d.pos(0), d.pos(1))
