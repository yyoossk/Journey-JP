# スクリプトの 場所（範囲）を 指す 人・看板・マップスクリプトを さがす
import sys, struct
sys.path.insert(0, '.')
import maps as M
lo, hi = int(sys.argv[2], 16) & 0x1FFFFFF, int(sys.argv[3], 16) & 0x1FFFFFF
for g, gn in enumerate(M.FR):
    for n in range(len(M.J[gn]) + (5 if g == 3 else 0)):
        try:
            h = M.header(g, n)
            ev, e = M.events(h)
        except Exception:
            continue
        for k, v in e.items():
            for x in v:
                p = (x.get('script') or x.get('arg') or 0) & 0x1FFFFFF
                if lo <= p < hi:
                    print(g, n, M.name(g, n), k, {a: (hex(b) if isinstance(b, int) and b > 255 else b) for a, b in x.items()})
        for t, p in M.mapscripts(h):
            if lo <= (p & 0x1FFFFFF) < hi: print(g, n, M.name(g, n), 'mapscript', t, hex(p))
