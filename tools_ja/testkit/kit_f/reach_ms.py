# マップを 歩き・なみのりで たどれるか（マスタートレーナーの おき場所の 確かめ。gen_master.py・t_reach.py が つかう）
#   マサラタウンの ワープから、マップの つながり・ワープ（ドアは 前から）・なみのり・だんさ を たどる。
#   しらべる こと：あたり（collision）・高さ（elevation、0 と 15 は どこでも、なみのりは 3 の りくから 水へ・水から 3 の りくへ）・
#   一方通行の かべ（0x30〜0x37）・だんさ（0x38〜0x3B）・人（いあいぎり・いわくだき・かいりきの 岩は 通れる とする）。
#   マップの スクリプトの setmetatile で あたり なしに なる マス（ポケモンやしきの スイッチの とびら など）は 通れる とする。
#   メタタイルの 属性は レイアウトの isFrlg で 読みかたが ちがう：1 ＝ u32（下 9 ビット）、2 ＝ u16（下 8 ビット・
#   Journey の 町と 道路）、0 ＝ エメラルドの u16。primary の 数は isFrlg が 0 で なければ 640。
import os, sys, struct, json
from collections import deque

R = 0x08000000
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.abspath(os.path.join(HERE, '..', '..'))
MAPGROUPS = 0x133C994
PASSGFX = {0x57, 0x181, 0x182, 0x183}        # かいりきの 岩・いあいぎりの 木・いわくだきの 岩（殿堂入りの あと）
SURF = {0x10, 0x11, 0x12, 0x13, 0x15, 0x1A, 0x1B, 0x50, 0x51, 0x52, 0x53}
JUMP = {0x38: (1, 0), 0x39: (-1, 0), 0x3A: (0, -1), 0x3B: (0, 1)}
DIRS = [(0, 1, 'S'), (0, -1, 'N'), (-1, 0, 'W'), (1, 0, 'E')]
IMP_OUT = {0x30: 'E', 0x31: 'W', 0x32: 'N', 0x33: 'S', 0x34: 'NE', 0x35: 'NW', 0x36: 'SE', 0x37: 'SW'}
OPP = {'E': 'W', 'W': 'E', 'N': 'S', 'S': 'N'}
CONDIR = {'S': 1, 'N': 2, 'W': 3, 'E': 4}
F_HIDE = 0x368


class World:
    def __init__(self, d, extra_block=None):
        self.d = bytes(d)
        self.c = {}
        self.extra_block = extra_block or {}      # (g, n) → {(x, y)}：これから おく 人
        self._walker = None

    def u16(self, o): return struct.unpack_from('<H', self.d, o)[0]
    def u32(self, o): return struct.unpack_from('<I', self.d, o)[0]
    def ok(self, p): return R <= p < R + len(self.d)

    def header(self, g, n):
        gp = self.u32(MAPGROUPS + 4 * g)
        if not self.ok(gp): return None
        hp = self.u32(gp - R + 4 * n)
        if not self.ok(hp): return None
        return hp - R

    def opened(self, hd):
        """その マップの スクリプトの setmetatile で あたり なし（impassable 0）に する マス"""
        if self._walker is None:
            sys.path.insert(0, TOOLS)
            from script_guard import Walker, STOP
            self._walker, self._stop = Walker(self.d), STOP
        W, d = self._walker, self.d
        roots = []
        ev = self.u32(hd + 4) - R
        no, nw, nc, nb = d[ev:ev + 4]
        for l, n_, size, off in ((self.u32(ev + 4) - R, no, 24, 16), (self.u32(ev + 12) - R, nc, 16, 12), (self.u32(ev + 16) - R, nb, 12, 8)):
            for k in range(n_):
                roots.append(self.u32(l + size * k + off))
        ms = self.u32(hd + 8) - R
        for k in range(16):
            t = d[ms + 5 * k]
            if t == 0 or t > 7: break
            p = self.u32(ms + 5 * k + 1)
            if t in (2, 4):
                for m in range(64):
                    q = p - R + 8 * m
                    if self.u16(q) == 0: break
                    roots.append(self.u32(q + 4))
            else:
                roots.append(p)
        out, seen, todo = set(), set(), [r - R for r in roots if self.ok(r)]
        while todo:
            a = todo.pop()
            for _ in range(400):
                if a in seen: break
                seen.add(a)
                n, args, name = W.decode(a)
                if n is None: break
                if d[a] == 0xA2:
                    x, y, mt, imp = struct.unpack_from('<HHHH', d, a + 1)
                    if x < 0x4000 and y < 0x4000 and imp == 0: out.add((x, y))
                for o, k in args:
                    if k == 'P' and self.ok(self.u32(o)) and len(seen) < 6000: todo.append(self.u32(o) - R)
                if d[a] in self._stop: break
                a += n
        return out

    def map(self, g, n):
        k = (g, n)
        if k in self.c: return self.c[k]
        hd = self.header(g, n)
        if hd is None:
            self.c[k] = None; return None
        d, u16, u32 = self.d, self.u16, self.u32
        lay = u32(hd) - R
        w, hh = struct.unpack_from('<ii', d, lay)
        mp = u32(lay + 12) - R
        prim, sec = u32(lay + 16) - R, u32(lay + 20) - R
        frlg = d[lay + 24]
        ev = u32(hd + 4) - R
        no, nw, nc, nb = d[ev:ev + 4]
        objs, warps, cons = [], [], []
        op = u32(ev + 4) - R
        for i in range(no):
            o = op + 24 * i
            x, y = struct.unpack_from('<hh', d, o + 4)
            objs.append(dict(lid=d[o], gfx=u16(o + 1), x=x, y=y, elev=d[o + 8], script=u32(o + 16), flag=u16(o + 20)))
        wp = u32(ev + 8) - R
        for i in range(nw):
            o = wp + 8 * i
            x, y = struct.unpack_from('<hh', d, o)
            warps.append(dict(x=x, y=y, wid=d[o + 5], n=d[o + 6], g=d[o + 7]))
        coords = set()
        cp = u32(ev + 12) - R
        for i in range(nc): coords.add(struct.unpack_from('<hh', d, cp + 16 * i))
        bgs = set()
        bp = u32(ev + 16) - R
        for i in range(nb): bgs.add(struct.unpack_from('<hh', d, bp + 12 * i))
        cptr = u32(hd + 12)
        if self.ok(cptr):
            cnt, lp = u32(cptr - R), u32(cptr - R + 4) - R
            for i in range(min(cnt, 8)):
                o = lp + 12 * i
                cons.append(dict(dir=d[o], off=struct.unpack_from('<i', d, o + 4)[0], g=d[o + 8], n=d[o + 9]))
        npri = 640 if frlg else 512
        opened = self.opened(hd)

        def tile(x, y):
            if not (0 <= x < w and 0 <= y < hh): return None
            v = u16(mp + 2 * (y * w + x))
            mt, col, el = v & 0x3FF, (v >> 10) & 3, v >> 12
            ts, i = (prim, mt) if mt < npri else (sec, mt - npri)
            attrs = u32(ts + 16) - R
            beh = (u32(attrs + 4 * i) & 0x1FF) if frlg == 1 else (u16(attrs + 2 * i) & 0xFF)
            if (x, y) in opened: col = 0
            return col, el, beh
        block = {(o['x'], o['y']) for o in objs if o['gfx'] not in PASSGFX}
        m = dict(g=g, n=n, hdr=hd, w=w, h=hh, objs=objs, warps=warps, cons=cons, tile=tile, frlg=frlg, block=block,
                 coords=coords, bgs=bgs, opened=opened)
        self.c[k] = m
        return m

    def blocked(self, m, x, y):
        return (x, y) in m['block'] or (x, y) in self.extra_block.get((m['g'], m['n']), ())

    def _warp_to(self, w, out):
        dm = self.map(w['g'], w['n'])
        if dm and w['wid'] != 0xFF and w['wid'] < len(dm['warps']):
            dw = dm['warps'][w['wid']]
            dt = dm['tile'](dw['x'], dw['y'])
            if dt:
                e = dt[1] if dt[1] not in (0, 15) else 3
                out.append((w['g'], w['n'], dw['x'], dw['y'], e, e, False))

    def bfs(self, starts):
        """状態 (群, 番号, x, y, いまの 高さ, まえの 高さ, なみのり中)"""
        seen = set(starts); q = deque(starts)
        mis = lambda z, el: not (z == 0 or el == 0 or el == 15 or el == z)

        def nz(z, pz, el):
            if el == 15: return z, pz
            return el, (el if el else pz)
        while q:
            st = q.popleft(); g, n, x, y, z, pz, sf = st
            m = self.map(g, n); t = m['tile'](x, y)
            if t is None: continue
            nxt = []
            if not sf:
                for w in m['warps']:
                    if (w['x'], w['y']) == (x, y): self._warp_to(w, nxt)
            for dx, dy, dn in DIRS:
                if dn in IMP_OUT.get(t[2], ''): continue
                nx, ny = x + dx, y + dy
                tm, tx, ty = m, nx, ny
                if not (0 <= nx < m['w'] and 0 <= ny < m['h']):
                    found = None
                    for cc in m['cons']:
                        if cc['dir'] != CONDIR[dn]: continue
                        cm = self.map(cc['g'], cc['n'])
                        if not cm: continue
                        a, b = {'S': (nx - cc['off'], 0), 'N': (nx - cc['off'], cm['h'] - 1),
                                'W': (cm['w'] - 1, ny - cc['off']), 'E': (0, ny - cc['off'])}[dn]
                        if 0 <= a < cm['w'] and 0 <= b < cm['h']: found = (cm, a, b)
                    if not found: continue
                    tm, tx, ty = found
                nt = tm['tile'](tx, ty)
                if nt is None: continue
                col, el, beh = nt
                if OPP[dn] in IMP_OUT.get(beh, ''): continue
                if beh in JUMP and JUMP[beh] == (dx, dy) and not sf:
                    jx, jy = tx + dx, ty + dy; jt = tm['tile'](jx, jy)
                    if jt and jt[0] == 0 and not self.blocked(tm, jx, jy):
                        z2, p2 = nz(z, pz, jt[1]); nxt.append((tm['g'], tm['n'], jx, jy, z2, p2, False))
                    continue
                bl = self.blocked(tm, tx, ty)
                if (col or bl) and not sf:
                    for w in tm['warps']:            # ドア（あたり ありの ワープ）は 前から
                        if (w['x'], w['y']) == (tx, ty): self._warp_to(w, nxt)
                if col or bl: continue
                if sf:
                    if mis(z, el):
                        if el == 3: nxt.append((tm['g'], tm['n'], tx, ty, 3, 3, False))
                        continue
                    z2, p2 = nz(z, pz, el); nxt.append((tm['g'], tm['n'], tx, ty, z2, p2, True))
                    continue
                if mis(z, el):
                    if beh in SURF and pz == 3: nxt.append((tm['g'], tm['n'], tx, ty, el, el, True))
                    continue
                z2, p2 = nz(z, pz, el)
                nxt.append((tm['g'], tm['n'], tx, ty, z2, p2, False))
            for s in nxt:
                if s not in seen: seen.add(s); q.append(s)
        return seen

    def from_pallet(self):
        pal = self.map(37, 0)
        return self.bfs([(37, 0, w['x'], w['y'], 3, 3, False) for w in pal['warps']])


def index(seen):
    by = {}
    for s in seen: by.setdefault(s[:4], []).append(s)
    return by


def talk_from(by, g, n, x, y, elev):
    """(x, y) に 立つ 高さ elev の 人に 話しかけられる 立ち位置（となりの マスと 歩き／なみのり）"""
    out = []
    for dx, dy, dn in DIRS:
        for s in by.get((g, n, x + dx, y + dy), []):
            if s[5] == 0 or elev == 0 or s[5] == elev:
                out.append((x + dx, y + dy, 'surf' if s[6] else 'walk'))
    return sorted(set(out))
