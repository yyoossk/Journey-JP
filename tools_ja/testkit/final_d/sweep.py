# python3 sweep.py name grp num x y [vers]   -> talks to every NPC and sign
import sys, hashlib
from f import *
name, grp, num, x0, y0 = sys.argv[1], *map(int, sys.argv[2:6])
vers = tuple(sys.argv[6].split(',')) if len(sys.argv) > 6 else ('jp', 'e5')
only = sys.argv[7] if len(sys.argv) > 7 else None
m = M('home', vers, name)
m.warp(grp, num, x0, y0, wid=0 if x0 < 0 else 0xFF)
m.keys('B B')
m.save('map_' + name)
ev = {t: map_events(m, t) for t in vers}
live = {t: {o['lid'] for o in objs_live(m, t)} for t in vers}
L = {t: layout(m, t) for t in vers}
targets = []
for o in ev['jp']['objs']:
    if o['lid'] in live['jp'] or not (o['flag'] and m.getflag('jp', o['flag'])): targets.append(('o', o['lid'], o['x'], o['y']))
for b in ev['jp']['bgs']:
    if b['kind'] < 5: targets.append(('b', 0, b['x'], b['y']))
print(name, 'targets', len(targets), [(a, b, c, d) for a, b, c, d in targets])
def hsh(f): return hashlib.md5(Image.open(f).tobytes()).hexdigest()
allrows = []
for ti, (kind, lid, tx, ty) in enumerate(targets):
    if only and str(ti) not in only.split(','): continue
    per = {}
    for t in vers:
        g = m.G[t]
        g.load_state('%s/map_%s_%s.ss' % (SS, name, t)); g.run(1)
        # find target position in this version
        cand = [(tx, ty)]
        if kind == 'o':
            ee = [o for o in ev[t]['objs'] if o['lid'] == lid]
            if ee: cand = [(ee[0]['x'], ee[0]['y'])]
        cx, cy = cand[0]
        occ = {(o['x'], o['y']) for o in objs_live(m, t)}
        spot = None
        for dx, dy, face in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down'), (0, 2, 'up'), (-2, 0, 'right'), (2, 0, 'left')):
            sx, sy = cx + dx, cy + dy
            if passable(L[t], sx, sy) and (sx, sy) not in occ:
                spot = (sx, sy, face); break
        fs = []
        if not spot:
            per[t] = fs; continue
        sub = M.__new__(M); sub.G = {t: g}; sub.vers = (t,); sub.n = collections.Counter(); sub.rows = []; sub.tag = name
        sub.warp(grp, num, spot[0], spot[1], wait=120)
        g.press(spot[2], 3, 10); g.run(10)
        bf = '%s/_base_%s_%d.png' % (SH, t, os.getpid()); g.shot(bf)
        base = Image.open(bf).crop((0, 112, 240, 160)).tobytes()
        for k in range(14):
            g.press('a', 6, 20); g.run(45)
            f = '%s/%s_%02d_%s_%02d.png' % (SH, name, ti, t, k); g.shot(f); fs.append(f)
            if k > 0 and Image.open(f).crop((0, 112, 240, 160)).tobytes() == base and sub.in_ow(t): break
            if not sub.in_ow(t) and k > 0:
                cb = sub.cb2(t)
                # battle?
                g.run(200)
                if not sub.in_ow(t):
                    fs += battle_loop(sub, t, '%s_%02d_bt' % (name, ti), every=3)
                    break
        for k in range(4): g.press('b', 6, 20); g.run(30)
        # dedupe
        out = []; last = None
        for f in fs:
            h = hsh(f)
            if h != last: out.append(f)
            last = h
        per[t] = out
    n = max(len(v) for v in per.values()) if per else 0
    for k in range(n):
        allrows.append([per[t][k] if k < len(per[t]) else None for t in vers])
    print(ti, kind, lid, tx, ty, {t: len(per[t]) for t in vers}, flush=True)
# split into pages of 24 rows
for p in range(0, len(allrows), 24):
    sheet(allrows[p:p + 24], '%s/sw_%s_%d.png' % (SH, name, p // 24), cols=2)
print('pages', (len(allrows) + 23) // 24)
