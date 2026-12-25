import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct, collections
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
SBP = 0x30054dc; SB2P = 0x30054d8
MAPH = 0x2005298; LAY = 0x3002818; OBJ = 0x200495c; CB2 = 0x3006a1c; CB2_OW = 0x81c8ddd
D2 = {(0, -1): 'up', (0, 1): 'down', (-1, 0): 'left', (1, 0): 'right'}
class One:
    def __init__(self, rom, st, out):
        self.g = GBA(rom); self.g.load_state(st); self.g.hold('none'); self.out = out; self.n = 0
        os.makedirs(out, exist_ok=True)
        self.tmp = f'{JJP_SCR}/gt/_t%d.bin' % os.getpid()
    def rd(self, a, n): return self.g.read(a, n, tmp=self.tmp)
    def sb1(self): return self.g.r32(SBP)
    def pos(self): return struct.unpack('<hh', self.rd(self.sb1(), 4))
    def ow(self): g=self.g; return g.r32(CB2) == CB2_OW and g.r8(0x3002009) == 2 and g.r8(0x3002008) == 0
    def layout(self):
        w, h, p = struct.unpack('<iiI', self.rd(LAY, 12)); m = self.rd(p, w * h * 2)
        return w, h, [struct.unpack_from('<H', m, k * 2)[0] for k in range(w * h)]
    def objs(self):
        od = self.rd(OBJ, 0x24 * 16); s = set()
        for o in range(0, len(od), 0x24):
            if od[o] & 1 and od[o + 8] not in (0xff, 0xfe):
                x, y = struct.unpack_from('<hh', od, o + 0x10); s.add((x - 7, y - 7))
        return s
    def step(self, d):
        g = self.g; p0 = self.pos(); g.hold(d)
        for _ in range(24):
            g.run(2)
            if self.pos() != p0 or not self.ow(): break
        g.hold('none'); g.run(16)
    def walkto(self, goal, noclip=False):
        blocked=set(); fails=collections.Counter()
        for it in range(300):
            x, y = self.pos()
            if (x, y) == goal: return 'ok'
            w, h, M = self.layout(); ob = self.objs(); ob.discard((x, y))
            prev = {(x, y): None}; q = collections.deque([(x, y)])
            while q:
                c = q.popleft()
                if c == goal: break
                for dx, dy in D2:
                    n = (c[0] + dx, c[1] + dy)
                    if n in prev or (c,n) in blocked or not (0 <= n[0] < w - 14 and 0 <= n[1] < h - 14): continue
                    mv = M[(n[1] + 7) * w + n[0] + 7]
                    if ((mv & 0xC00) and not noclip) or n in ob: continue
                    prev[n] = c; q.append(n)
            if goal not in prev: return 'nopath %s' % ((x, y),)
            n = goal
            while prev[n] != (x, y): n = prev[n]
            self.step(D2[(n[0] - x, n[1] - y)])
            if self.pos() == (x, y):
                fails[((x,y),n)] += 1
                if fails[((x,y),n)] >= 3: blocked.add(((x,y),n))
        return 'timeout'
    def face(self, d): self.g.hold(d); self.g.run(3); self.g.hold('none'); self.g.run(10)
    def press(self, k, wait=40): self.g.press(k, 6, 20); self.g.run(wait)
    def snap(self, name=None):
        self.n += 1; f = '%s/%03d_%s.png' % (self.out, self.n, name or 's'); self.g.shot(f); return f
    def coins(self, v=None):
        sb1=self.sb1(); sb2=self.g.r32(SB2P); key=self.g.r16(sb2+0xAC)
        if v is not None: self.g.w16(sb1+0x494, v ^ key)
        return self.g.r16(sb1+0x494) ^ key
    def setflag(self, f, on=True):
        a=self.sb1()+0x1270+f//8; v=self.g.r8(a)
        self.g.w8(a, (v|(1<<(f%8))) if on else (v&~(1<<(f%8))))
    def var(self, v): return self.g.r16({0x8004:0x2004842,0x8005:0x2004840,0x8006:0x200483E,0x8008:0x200483A,0x800D:0x2004832}[v])
