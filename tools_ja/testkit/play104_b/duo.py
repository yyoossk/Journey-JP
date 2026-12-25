"""英語版 v1.0.4 と日本語版（work/scratch/jp104_a.gba）を同じ入力で並べて動かす（play104_b 用）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct, collections
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image, ImageChops

EN = f'{JJP_ROOT}/roms/journey_v104.gba'
JP = os.environ.get('JPROM', f'{JJP_SCR}/jp104_c.gba')
D = f'{JJP_TK}/play104_b'
SBP = 0x30054dc          # gSaveBlock1Ptr
MAPH = 0x2005298         # gMapHeader
LAY = 0x3002818          # gBackupMapLayout
OBJ = 0x200495c          # gObjectEvents
CB2 = 0x3006a1c          # gMain.callback2
CB2_OW = 0x81c8ddd
DIRS = {(0, -1): 'up', (0, 1): 'down', (-1, 0): 'left', (1, 0): 'right'}
_n = [0]
BFIX = [0]
RUNAWAY = [1]


class Duo:
    def __init__(self, st=None):
        self.G = [GBA(EN), GBA(JP)]
        self.tmp = [D + '_t%d_%d.bin' % (os.getpid(), i) for i in range(2)]
        if st: self.load(st)
        self.log = []

    def load(self, st):
        for v, g in zip(('en', 'jp'), self.G):
            g.load_state(D + 'st/%s.%s.ss' % (st, v)); g.hold('none')

    def save(self, st):
        os.makedirs(D + 'st', exist_ok=True)
        for v, g in zip(('en', 'jp'), self.G):
            g.save_state(D + 'st/%s.%s.ss' % (st, v))

    def rd(self, i, a, n): return self.G[i].read(a, n, tmp=self.tmp[i])

    def pos(self, i=1):
        sb = self.G[i].r32(SBP)
        x, y = struct.unpack('<hh', self.rd(i, sb, 4))
        return x, y

    def loc(self, i=1):
        sb = self.G[i].r32(SBP)
        b = self.rd(i, sb + 4, 2)
        return b[0], b[1]

    def ow(self, i): return self.G[i].r32(CB2) == CB2_OW and self.G[i].r8(0x3002009) == 2 and self.G[i].r8(0x3002008) == 0

    def layout(self, i=1):
        w, h, p = struct.unpack('<iiI', self.rd(i, LAY, 12))
        m = self.rd(i, p, w * h * 2)
        return w, h, [struct.unpack_from('<H', m, k * 2)[0] for k in range(w * h)]

    def objs(self, i=1):
        od = self.rd(i, OBJ, 0x24 * 16)
        s = set()
        for o in range(0, len(od), 0x24):
            if od[o] & 1 and od[o + 8] not in (0xff, 0xfe):
                x, y = struct.unpack_from('<hh', od, o + 0x10)
                s.add((x - 7, y - 7))
        return s

    # ---- 入力 ----
    def each(self, f):
        for g in self.G: f(g)

    def press(self, k, n=1, wait=30):
        for _ in range(n):
            for g in self.G: g.press(k, 6, 20); g.run(wait)

    def run(self, n):
        for g in self.G: g.run(n)

    def snap(self, name=None):
        _n[0] += 1
        name = name or 'x%05d' % _n[0]
        fs = []
        for v, g in zip(('en', 'jp'), self.G):
            f = D + 'shots/%s_%s.png' % (name, v)
            g.shot(f); fs.append(f)
        self.log.append(fs)
        return fs

    # ---- 戦闘 ----
    def battle_one(self, i, run_away=False, maxit=400):
        """i 番の機械の戦闘が終わるまで A を押す（run_away なら にげる）"""
        g = self.G[i]
        for it in range(maxit):
            if self.ow(i):
                g.run(30)
                if self.ow(i):
                    refresh(self); return True
            if run_away and it % 6 == 5:
                # たたかう/バッグ/ポケモン/にげる の にげる（右下）
                g.press('right', 6, 10); g.press('down', 6, 10); g.press('a', 6, 40)
            else:
                cb = g.r32(CB2)
                if cb == 0x8243b59: g.press('down' if it % 3 == 0 else 'a', 6, 30)
                else: g.press('a' if cb == 0x808e799 else 'b', 6, 30)
        return False

    # ---- 移動 ----
    def tele(self, grp, num, x, y):
        """家などのドアを使わない移動：今いるマップのワープを全部ダイナミックワープにする（テスト用）"""
        for i, g in enumerate(self.G):
            ev = g.r32(MAPH + 4)
            cnt = self.rd(i, ev, 4); ptrs = struct.unpack('<IIII', self.rd(i, ev + 4, 16))
            nw = cnt[1]
            warps = bytearray(self.rd(i, ptrs[1], 8 * nw))
            for k in range(nw): warps[8 * k + 6] = 0x7F; warps[8 * k + 7] = 0x7F
            FREE = 0x0203FC00
            for k, b in enumerate(warps): g.w8(FREE + 0x20 + k, b)
            newev = bytes(cnt) + struct.pack('<IIII', ptrs[0], FREE + 0x20, ptrs[2], ptrs[3])
            for k, b in enumerate(newev): g.w8(FREE + k, b)
            g.w32(MAPH + 4, FREE)
            sb = g.r32(SBP)
            dyn = struct.pack('<bbbbhh', grp, num, -1, 0, x, y)
            for k, b in enumerate(dyn): g.w8(sb + 0x14 + k, b)

    def step1(self, i, d):
        g = self.G[i]; p0 = self.pos(i)
        g.hold(d)
        for _ in range(24):
            g.run(2)
            if self.pos(i) != p0 or not self.ow(i): break
        g.hold('none'); g.run(16)

    def step(self, d, frames=16):
        """両方を1マス動かす"""
        for i in range(2): self.step1(i, d)
        return [self.pos(0), self.pos(1)]

    def settle(self, run_away=False, shots=None):
        """戦闘や会話中なら終わらせる（両方そろって A を押し、ときどき画面をとる）"""
        for _ in range(5):
            if self.ow(0) and self.ow(1): return
            self.run(40)
        self.nb = getattr(self, 'nb', 0) + 1
        tag = '%sbt%03d' % (getattr(self, 'tagp', ''), self.nb)
        out = []
        for it in range(500):
            a, b = self.ow(0), self.ow(1)
            if all(g.r32(CB2) == CB2_OW for g in self.G):
                self.owc = getattr(self, 'owc', 0) + 1
                if self.owc > 25: self.owc = 0; break
            else: self.owc = 0
            if a and b:
                self.run(40)
                if self.ow(0) and self.ow(1): break
            for i, g in enumerate(self.G):
                if not self.ow(i) and g.r32(CB2) == 0x808e799 and BFIX[0]: bfix(g, it)
                if not self.ow(i):
                    inb = g.r32(CB2) != CB2_OW
                    cb = g.r32(CB2)
                    if cb == CB2_OW: g.press('b', 6, 10)
                    elif cb == 0x808e799 and RUNAWAY[0]:
                        g.press('b', 6, 10); g.run(50)
                        g.press('right', 6, 10); g.run(6); g.press('down', 6, 10); g.run(6); g.press('a', 6, 10)
                    elif cb == 0x808e799: g.press('a', 6, 10)
                    elif cb == 0x8243b59: g.press('b' if RUNAWAY[0] and it % 8 else ('down' if it % 3 == 0 else 'a'), 6, 10)
                    else: g.press('b', 6, 10)
                g.run(30)
            if it % 2 == 0:
                out.append(self.snap('%s_%03d' % (tag, it)))
                for vi in (0, 1):
                    im = Image.open(out[-1][vi]).convert('L')
                    if im.getextrema()[1] < 8:
                        self.black = getattr(self, 'black', [0, 0]); self.black[vi] += 1
                        if self.black[vi] == 15:
                            self.save('black_%s_%d' % (tag, vi)); print('BLACK', tag, vi, flush=True)
                            raise RuntimeError('black screen %d' % vi)
                    else:
                        self.black = getattr(self, 'black', [0, 0]); self.black[vi] = 0
        self.battles = getattr(self, 'battles', []) + [(tag, out)]
        refresh(self)

    def walkto(self, goal, maxsteps=600, noclip=False, allow_battle=True, run_away=True, edge=None):
        """BFS で goal=(x,y)（マップ座標）へ。両方が同じ所にいるようにそろえる"""
        D2 = {(0, -1): 'up', (0, 1): 'down', (-1, 0): 'left', (1, 0): 'right'}
        blocked = set(); fails = collections.Counter()
        L0 = self.loc(1)
        for it in range(maxsteps):
            self.settle(run_away)
            if self.loc(1) != L0: return 'mapchange'
            w, h, M = self.layout(1); x, y = self.pos(1)
            if (x, y) == goal:
                # EN もそろえる
                if self.pos(0) != goal: self._follow(0, goal)
                return 'ok'
            ob = self.objs(1); ob.discard((x, y))
            wt = self.warptiles(1)

            def bfs(ob):
                prev = {(x, y): None}; q = collections.deque([(x, y)])
                while q:
                    c = q.popleft()
                    if c == goal: return prev
                    for dx, dy in D2:
                        n = (c[0] + dx, c[1] + dy)
                        if n in prev or (c, n) in blocked: continue
                        if not (0 <= n[0] < w - 14 and 0 <= n[1] < h - 14): continue
                        mv = M[(n[1] + 7) * w + n[0] + 7]
                        if ((mv & 0xC00 or mv >> 12 == 1) and not noclip and n != goal) or (n in ob and n != goal): continue
                        if n in wt and n != goal: continue
                        prev[n] = c; q.append(n)
                return None
            prev = bfs(ob) or bfs(set())
            if not prev: return 'nopath %s' % ((x, y),)
            n = goal
            while prev[n] != (x, y): n = prev[n]
            d = D2[(n[0] - x, n[1] - y)]
            ps = self.step(d)
            # EN が遅れたら同じ所へ
            if ps[1] == (x, y):
                fails[((x, y), n)] += 1
                if fails[((x, y), n)] >= 3: blocked.add(((x, y), n))
            if ps[0] != ps[1] and self.ow(0) and self.ow(1) and self.loc(0) == self.loc(1):
                self._follow(0, ps[1])
        return 'timeout'

    def _follow(self, i, goal):
        L = self.loc(i)
        for _ in range(80):
            if not self.ow(i): self.battle_one(i)
            if self.loc(i) != L: return
            x, y = self.pos(i)
            if (x, y) == goal: return True
            w, h, M = self.layout(i)
            ob = self.objs(i); ob.discard((x, y)); ob |= {t for t in self.warptiles(i) if t != goal}
            prev = {(x, y): None}; q = collections.deque([(x, y)])
            while q:
                c = q.popleft()
                if c == goal: break
                for dx, dy in DIRS:
                    n = (c[0] + dx, c[1] + dy)
                    if n in prev or not (0 <= n[0] < w - 14 and 0 <= n[1] < h - 14): continue
                    if ((M[(n[1] + 7) * w + n[0] + 7] & 0xC00 or M[(n[1] + 7) * w + n[0] + 7] >> 12 == 1) and n != goal) or (n in ob and n != goal): continue
                    prev[n] = c; q.append(n)
            if goal not in prev: return False
            n = goal
            while prev[n] != (x, y): n = prev[n]
            self.step1(i, DIRS[(n[0] - x, n[1] - y)])

    def warptiles(self, i):
        ev = self.G[i].r32(MAPH + 4)
        cnt = self.rd(i, ev, 4); p = struct.unpack('<I', self.rd(i, ev + 8, 4))[0]
        wd = self.rd(i, p, 8 * cnt[1]) if cnt[1] else b''
        return {struct.unpack_from('<hh', wd, 8 * k) for k in range(cnt[1])}

    def face(self, d):
        for g in self.G: g.hold(d); g.run(3); g.hold('none'); g.run(10)

    def talk(self, name, maxp=14, key='a', wait=45):
        """A を押して会話を進め、毎ページの画面をとる。両方が歩ける状態に戻ったら終わり"""
        out = []
        base = None
        for p in range(maxp):
            for g in self.G: g.press(key, 6, 10); g.run(wait)
            fs = self.snap('%s_p%02d' % (name, p)); out.append(fs)
            # 終わりの判定：スクリプトが動いていない（ScriptContext）がわからないので、画面が変わらなくなったら
            if p >= 1:
                same = all(_same(out[-1][k], out[-2][k]) for k in range(2))
                if same: out.pop(); break
            key = 'a'
        return out

    def close(self):
        for g in self.G: g.close()


def bfix(g, k=0):
    """テスト用：戦闘中、こちらの HP・PP をもどし、相手の HP を 1 にする（わざ1を ときどき入れかえる）"""
    base = 0x2002d4c
    mv = 551 if (k // 25) % 2 == 0 else 557
    if g.r16(base + 0xC) != mv: g.w16(base + 0xC, mv)
    for sl in (0, 2):
        b2 = base + 0x8c * sl
        if g.r16(b2) and g.r16(b2 + 0x2E):
            mh = g.r16(b2 + 0x2E)
            if g.r16(b2 + 0x2A) < mh: g.w16(b2 + 0x2A, mh)
            if g.r8(b2 + 0x25) < 5: g.w8(b2 + 0x25, 16)
    for e in (1, 3):
        if g.r16(base + 0x8c * e + 0x2A) > 1: g.w16(base + 0x8c * e + 0x2A, 1)


def _same(a, b):
    return ImageChops.difference(Image.open(a).convert('RGB'), Image.open(b).convert('RGB')).getbbox() is None


def sheet(pairs, out, cols=2):
    pairs = [p for p in pairs if not _same(p[0], p[1])]
    if not pairs: return
    im = Image.new('RGB', (488 * cols, 164 * ((len(pairs) + cols - 1) // cols)), (60, 60, 60))
    for i, (a, b) in enumerate(pairs):
        x, y = (i % cols) * 488, (i // cols) * 164
        im.paste(Image.open(a), (x, y)); im.paste(Image.open(b), (x + 242, y))
    im.save(out)


def events(d, i=1):
    ev = d.G[i].r32(MAPH + 4)
    cnt = d.rd(i, ev, 4); ptrs = struct.unpack('<IIII', d.rd(i, ev + 4, 16))
    objs = []
    od = d.rd(i, ptrs[0], 24 * cnt[0]) if cnt[0] else b''
    for k in range(cnt[0]):
        b = od[24 * k:24 * k + 24]
        objs.append(dict(k=k, lid=b[0], gfx=b[1], x=struct.unpack_from('<h', b, 4)[0], y=struct.unpack_from('<h', b, 6)[0],
                         mv=b[9], tt=b[12], scr=struct.unpack_from('<I', b, 16)[0], flag=struct.unpack_from('<H', b, 20)[0]))
    bgs = []
    bd = d.rd(i, ptrs[3], 12 * cnt[3]) if cnt[3] else b''
    for k in range(cnt[3]):
        b = bd[12 * k:12 * k + 12]
        bgs.append(dict(x=struct.unpack_from('<h', b, 0)[0], y=struct.unpack_from('<h', b, 2)[0], kind=b[5], arg=struct.unpack_from('<I', b, 8)[0]))
    wd = d.rd(i, ptrs[1], 8 * cnt[1]) if cnt[1] else b''
    warps = []
    for k in range(cnt[1]):
        b = wd[8 * k:8 * k + 8]
        warps.append(dict(x=struct.unpack_from('<h', b, 0)[0], y=struct.unpack_from('<h', b, 2)[0], wid=b[5], num=b[6], grp=b[7]))
    return objs, bgs, warps


def live_objs(d, i=1):
    """今マップにいる人（localId → 座標）"""
    od = d.rd(i, OBJ, 0x24 * 16)
    r = {}
    for o in range(0, len(od), 0x24):
        if od[o] & 1 and od[o + 8] not in (0xff, 0xfe):
            x, y = struct.unpack_from('<hh', od, o + 0x10)
            r[od[o + 8]] = (x - 7, y - 7)
    return r


def approach(d, x, y, prefer=None, lid=None):
    """(x,y) の人・看板のとなりへ歩いて、そちらを向く。lid があれば それぞれの機械の その人の今の場所へ"""
    opts = [((0, 1), 'up'), ((-1, 0), 'right'), ((1, 0), 'left'), ((0, -1), 'down')]
    if prefer: opts.sort(key=lambda t: t[1] != prefer)
    # まず JP をそろえて歩かせる（両方いっしょ）
    w, h, M = d.layout(1)
    free = lambda a, b: 0 <= a < w - 14 and 0 <= b < h - 14 and not M[(b + 7) * w + a + 7] & 0xC00
    done = False
    for (dx, dy), f in opts:
        if free(x + dx, y + dy):
            r = d.walkto((x + dx, y + dy), maxsteps=250)
            if r == 'ok':
                done = True; break
            if r == 'mapchange': return False
    if not done: return False
    for i in range(2):
        tx, ty = x, y
        if lid is not None:
            lo = live_objs(d, i)
            if lid not in lo: return False
            tx, ty = lo[lid]
        px, py = d.pos(i)
        rel = (tx - px, ty - py)
        if abs(rel[0]) + abs(rel[1]) != 1:
            ok = False
            for (dx, dy), f in opts:
                if free(tx + dx, ty + dy) and d._follow(i, (tx + dx, ty + dy)):
                    ok = True; break
            if not ok: return False
            px, py = d.pos(i); rel = (tx - px, ty - py)
        if abs(rel[0]) + abs(rel[1]) != 1: return False
        g = d.G[i]; g.hold(DIRS[rel]); g.run(3); g.hold('none'); g.run(10)
    return True


def talk_until_free(d, name, maxp=16, wait=50):
    """A で会話を進めて毎ページとる。両方が歩ける状態（スクリプト終了）になったら終わり"""
    out = []
    for p in range(maxp):
        for i, g in enumerate(d.G):
            if p == 0 or not d.ow(i): g.press('a' if p == 0 else 'b', 6, 10)
            g.run(wait)
        if p >= 1 and d.ow(0) and d.ow(1): break
        out.append(d.snap('%s_p%02d' % (name, p)))
        if d.G[0].r32(CB2) != CB2_OW and d.G[1].r32(CB2) != CB2_OW: break
    return out


def reach(d):
    w, h, M = d.layout(1); x0, y0 = d.pos(1)
    W, H = w - 14, h - 14
    prev = {(x0, y0): None}; q = collections.deque([(x0, y0)])
    while q:
        c = q.popleft()
        for dx, dy in DIRS:
            n = (c[0] + dx, c[1] + dy)
            if n in prev or not (0 <= n[0] < W and 0 <= n[1] < H): continue
            if M[(n[1] + 7) * w + n[0] + 7] & 0xC00 or M[(n[1] + 7) * w + n[0] + 7] >> 12 == 1: continue
            prev[n] = c; q.append(n)
    return prev, W, H


def goedge(d, side, near=None):
    """side N/S/E/W のマップのはしへ歩いて、となりのマップへ出る"""
    L = d.loc(1)
    for attempt in range(4):
        prev, W, H = reach(d)
        cand = [c for c in prev if (side == 'N' and c[1] == 0) or (side == 'S' and c[1] == H - 1)
                or (side == 'W' and c[0] == 0) or (side == 'E' and c[0] == W - 1)]
        if not cand: return 'noedge'
        x0, y0 = d.pos(1)
        ref = near or (x0, y0)
        cand.sort(key=lambda c: abs(c[0] - ref[0]) + abs(c[1] - ref[1]))
        c = cand[attempt % len(cand)]
        r = d.walkto(c, maxsteps=800)
        if r == 'mapchange' and d.loc(1) != L: break
        dd = dict(N='up', S='down', W='left', E='right')[side]
        for g in d.G: g.hold(dd); g.run(40); g.hold('none'); g.run(20)
        d.settle()
        if d.loc(1) != L: break
    # EN がおくれていたらそろえる
    for _ in range(5):
        if d.loc(0) == d.loc(1) and d.pos(0) == d.pos(1): break
        if d.loc(0) != d.loc(1):
            g = d.G[0]; dd = dict(N='up', S='down', W='left', E='right')[side]
            g.hold(dd); g.run(20); g.hold('none'); g.run(10)
        else:
            d._follow(0, d.pos(1))
    return 'ok %s %s %s' % (d.loc(1), d.pos(1), d.pos(0))


def enter(d, x, y, dirs=('down', 'up', 'left', 'right')):
    L = d.loc(1)
    r = d.walkto((x, y), maxsteps=800)
    if r != 'mapchange' and d.loc(1) == L:
        for dd in dirs:
            if d.loc(1) != L: break
            if d.pos(1) != (x, y): d.walkto((x, y), maxsteps=40)
            for g in d.G: g.hold(dd); g.run(24); g.hold('none'); g.run(10)
            d.run(120)
    d.run(120)
    # EN
    if d.loc(0) != d.loc(1):
        d._follow(0, (x, y))
        for dd in dirs:
            if d.loc(0) == d.loc(1): break
            g = d.G[0]; g.hold(dd); g.run(24); g.hold('none'); g.run(130)
    return d.loc(1) != L and d.loc(0) == d.loc(1)


PARTY = 0x2036130
ORDER = [[0,0,0,0,0,0,1,1,2,3,2,3,1,1,2,3,2,3,1,1,2,3,2,3],
         [1,1,2,3,2,3,0,0,0,0,0,0,2,3,1,1,3,2,2,3,1,1,3,2],
         [2,3,1,1,3,2,2,3,1,1,3,2,0,0,0,0,0,0,3,2,3,2,1,1],
         [3,2,3,2,1,1,3,2,3,2,1,1,3,2,3,2,1,1,0,0,0,0,0,0]]


def refresh(d):
    """てもちの PP と HP をもとにもどす（テスト用。戦闘の外で）"""
    for i, g in enumerate(d.G):
        if g.r32(CB2) != CB2_OW: continue
        for slot in range(6):
            a = PARTY + 100 * slot
            m = bytearray(d.rd(i, a, 100))
            pid, otid = struct.unpack_from('<II', m, 0)
            if pid == 0 and otid == 0: continue
            key = pid ^ otid
            raw = bytearray(48)
            for k in range(12):
                struct.pack_into('<I', raw, 4 * k, struct.unpack_from('<I', m, 0x20 + 4 * k)[0] ^ key)
            p = ORDER[1][pid % 24]
            for k in range(4):
                if struct.unpack_from('<H', raw, 12 * p + 2 * k)[0]: raw[12 * p + 8 + k] = 40
            ck = 0
            for k in range(12):
                v = struct.unpack_from('<I', raw, 4 * k)[0]
                ck += v + (v >> 16)
            struct.pack_into('<H', m, 0x1C, ck & 0xFFFF)
            for k in range(12):
                struct.pack_into('<I', m, 0x20 + 4 * k, struct.unpack_from('<I', raw, 4 * k)[0] ^ key)
            struct.pack_into('<I', m, 0x50, 0)
            m[0x56:0x58] = m[0x58:0x5A]
            for k in (0x1C, 0x1D):
                g.w8(a + k, m[k])
            for k in range(0x20, 0x50, 4):
                g.w32(a + k, struct.unpack_from('<I', m, k)[0])
            g.w32(a + 0x50, 0); g.w16(a + 0x56, struct.unpack_from('<H', m, 0x58)[0])


def setspecies(d, slot, species):
    """てもちの slot 番の しゅぞくを書きかえる（テスト用：交換の相手を用意する）"""
    for i, g in enumerate(d.G):
        a = PARTY + 100 * slot
        m = bytearray(d.rd(i, a, 100))
        pid, otid = struct.unpack_from('<II', m, 0)
        key = pid ^ otid
        raw = bytearray(48)
        for k in range(12):
            struct.pack_into('<I', raw, 4 * k, struct.unpack_from('<I', m, 0x20 + 4 * k)[0] ^ key)
        p = ORDER[0][pid % 24]
        v = struct.unpack_from('<H', raw, 12 * p)[0]
        struct.pack_into('<H', raw, 12 * p, (v & ~0x7FF) | species)
        ck = 0
        for k in range(12):
            v = struct.unpack_from('<I', raw, 4 * k)[0]
            ck += v + (v >> 16)
        g.w16(a + 0x1C, ck & 0xFFFF)
        for k in range(12):
            g.w32(a + 0x20 + 4 * k, struct.unpack_from('<I', raw, 4 * k)[0] ^ key)
