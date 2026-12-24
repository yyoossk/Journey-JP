"""python3 explore.py IN NAME OUT 'grp:num,grp:num...'(入ってよいマップ) [maxdepth]
今いるマップを調べ、ドア・階段から入れるマップを順に（歩いて）たずねて、人と看板に話しかける"""
import sys, json
from duo import *
from duo import _same
inp, name, outst, allow = sys.argv[1:5]
maxdepth = int(sys.argv[5]) if len(sys.argv) > 5 else 3
allow = set(tuple(map(int, a.split(':'))) for a in allow.split(',')) if allow != '-' else None
d = Duo(inp); d.tagp = name
visited = set()
report = []
ALLS = []


def sweep_here(tag):
    objs, bgs, warps = events(d)
    L0 = d.loc(1)
    res = []
    done = set()
    for o in objs:
        if not o['scr']: continue
        if d.loc(1) != L0: report.append('%s left map!' % tag); break
        live = live_objs(d)
        if o['lid'] not in live:
            prev, W, H = reach(d)
            wt = d.warptiles(1)
            prev = [c for c in prev if c not in wt]
            c = min(prev, key=lambda c: abs(c[0] - o['x']) + abs(c[1] - o['y']))
            if abs(c[0] - o['x']) + abs(c[1] - o['y']) > 12: continue
            d.walkto(c, maxsteps=400)
            live = live_objs(d)
            if o['lid'] not in live: continue
        x, y = live[o['lid']]
        if not approach(d, x, y, lid=o['lid']):
            report.append('%s unreachable obj %d %s' % (tag, o['k'], (x, y))); continue
        r = talk_until_free(d, '%s_o%02d' % (tag, o['k']))
        d.settle()
        res.append(r)
    for k, b in enumerate(bgs):
        if b['kind'] > 4: continue
        if d.loc(1) != L0: report.append('%s left map!' % tag); break
        if not approach(d, b['x'], b['y'], 'up'):
            report.append('%s unreachable sign %d %s' % (tag, k, (b['x'], b['y']))); continue
        r = talk_until_free(d, '%s_s%02d' % (tag, k))
        res.append(r)
    pairs = [p for r in res for p in r if not _same(p[0], p[1])]
    for i in range(0, len(pairs), 16):
        sheet(pairs[i:i + 16], D + 'sheets/%s_%02d.png' % (tag, i // 16))
    ALLS.append((tag, len(pairs)))
    print('swept', tag, len(pairs), 'pages', (len(pairs) + 15) // 16, flush=True)


def go_back(arr):
    L = d.loc(1)
    if d.pos(1) != arr:
        d.walkto(arr, maxsteps=300)
    for dd in ('down', 'up', 'left', 'right'):
        for g in d.G: g.hold(dd); g.run(24); g.hold('none'); g.run(10)
        d.run(150)
        if d.loc(1) != L: break
        if d.pos(1) != arr: d.walkto(arr, maxsteps=50)
    d.run(60)
    return d.loc(1) != L


def explore(depth):
    L = d.loc(1); visited.add(L)
    tag = '%s_%d_%d' % (name, L[0], L[1])
    sweep_here(tag)
    if depth >= maxdepth: return
    objs, bgs, warps = events(d)
    seen_dest = set()
    for wp in warps:
        dest = (wp['grp'], wp['num'])
        if dest in visited or dest in seen_dest or wp['grp'] == 0x7f: continue
        if allow is not None and dest not in allow: continue
        seen_dest.add(dest)
        r = d.walkto((wp['x'], wp['y']), maxsteps=400)
        if r != 'mapchange':
            # 立ったまま方向を押す（マット）
            for dd in ('down', 'up', 'left', 'right'):
                if d.loc(1) != L: break
                if d.pos(1) != (wp['x'], wp['y']): d.walkto((wp['x'], wp['y']), maxsteps=40)
                for g in d.G: g.hold(dd); g.run(24); g.hold('none'); g.run(10)
                d.run(120)
        d.run(120)
        if d.loc(1) != L and d.loc(0) == d.loc(1):
            if d.loc(1) != dest: report.append('warp %s went to %s' % (dest, d.loc(1)))
            arr = d.pos(1)
            if d.loc(1) not in visited:
                explore(depth + 1)
            ok = go_back(arr)
            if not ok or d.loc(1) != L:
                report.append('could not return from %s (now %s)' % (dest, d.loc(1)))
                return
        else:
            report.append('%s could not enter %s at %s (r=%s loc en %s jp %s)' % (L, dest, (wp['x'], wp['y']), r, d.loc(0), d.loc(1)))
            if d.loc(1) != L: return


explore(0)
d.save(outst)
print('\n'.join(report))
for tag, out in getattr(d, 'battles', []):
    print('battle', tag, len(out))
json.dump(dict(visited=sorted(visited), report=report, sheets=ALLS, battles=[(t, [p for p in o]) for t, o in getattr(d, 'battles', [])]), open(D + 'res_%s.json' % name, 'w'))
