# kit_b（かせき・そだてや・つり・サファリ）の 確かめの 道具。final_f/f.py が もと。
#   kb＝機能を 入れた 日本語版（JP_ROM、ふつう work/journey_jp.gba）、jb＝入れない 日本語版（KB_BASE、work/scratch/kitb_base.gba）、e5＝英語 v1.0.5
#   ステートは FF_DIR（work/scratch/kitb）/ss/<名前>_<kb|jb|e5>.ss。stcopy.sh で work/scratch/final_c・final_d の _jp を kb・jb に 写す
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, os, collections
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image

V = {
    'jp': dict(rom=os.environ.get('JP_ROM', JJP_ROM), main=0x3006a18, ow=0x81c8ddd, sb1=0x30054dc, sb2=0x30054d8, hdr=0x2005298,
               obj=0x200495c, lay=0x3002818, party=0x2036130, count=0x203611c, bmons=0x2002d4c, si=0x9C5278),
    'jb': None,
    'e4': dict(rom=f'{JJP_ROOT}/roms/journey_v104.gba', main=0x3006a18, ow=0x81c8ddd, sb1=0x30054dc,
               sb2=0x30054d8, hdr=0x2005298, obj=0x200495c, lay=0x3002818, party=0x2036130, count=0x203611c,
               bmons=0x2002d4c, si=0x9C5278),
    'e5': dict(rom=f'{JJP_ROOT}/roms/journey_v105.gba', main=0x3002aa8, ow=0x81f0aa5, sb1=0x3002798,
               sb2=0x3002794, hdr=0x2000070, obj=0x200327c, lay=0x3003de8, party=0x2005568, count=0x2000058,
               bmons=0x200084c, si=0xace38c),
}
V['jb'] = dict(V['jp'], rom=os.environ.get('KB_BASE', f'{JJP_SCR}/kitb_base.gba'))
V['kb'] = dict(V['jp'], rom=os.environ.get('JP_ROM', JJP_ROM))
ROMS = {}
def romd(t):
    if t not in ROMS: ROMS[t] = open(V[t]['rom'], 'rb').read()
    return ROMS[t]
W = os.environ.get('FF_DIR', f'{JJP_SCR}/kitb')
SS = W + '/ss'
SH = W + '/shots'
FREE = 0x0203FC00
KM = {'A': 'a', 'B': 'b', 'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right', 'S': 'start', 'E': 'select', 'Lb': 'l', 'Rb': 'r'}

class M:
    """several versions side by side. vers e.g. ('jp','e5')"""
    def __init__(self, state, vers=('jp', 'e5'), tag='x'):
        self.vers = vers; self.G = {}; self.tag = tag
        for t in vers:
            sav = W + '/sav/_%s_%s_%d.sav' % (tag, t, os.getpid())
            if os.path.exists(sav): os.remove(sav)
            self.G[t] = GBA(V[t]['rom'], sav=sav)
        if state: self.load(state)
        self.n = collections.Counter(); self.rows = []
    def load(self, st):
        for t, g in self.G.items(): g.load_state('%s/%s_%s.ss' % (SS, st, t)); g.run(1)
    def save(self, st):
        for t, g in self.G.items(): g.save_state('%s/%s_%s.ss' % (SS, st, t))
    def run(self, n):
        for g in self.G.values(): g.run(n)
    def keys(self, s, name=None, every=False):
        """'A*3 U D W60 HU20 .' ; '.' = shot"""
        out = []
        for t in s.split():
            if t == '.':
                out.append(self.shot(name)); continue
            if t.startswith('W'): self.run(int(t[1:]))
            elif t.startswith('H'):
                k = t[1]; n = int(t[2:])
                for g in self.G.values(): g.hold(KM[k])
                self.run(n)
                for g in self.G.values(): g.hold('none')
                self.run(10)
            else:
                n = 1
                if '*' in t: t, n = t.split('*'); n = int(n)
                for _ in range(n):
                    for g in self.G.values(): g.press(KM[t], 6, 20)
                    self.run(30)
                    if every: out.append(self.shot(name))
        return out
    def shot(self, name=None):
        name = name or self.tag
        self.n[name] += 1
        fs = []
        for t, g in self.G.items():
            f = '%s/%s_%03d_%s.png' % (SH, name, self.n[name], t); g.shot(f); fs.append(f)
        self.rows.append(fs)
        return fs
    def flush(self, out, cols=2):
        sheet(self.rows, SH + '/' + out + '.png', cols); self.rows = []
    def a(self, t): return V[t]
    def rd(self, t, a, n): return self.G[t].read(a, n, tmp=W + '/_r_%s_%d.bin' % (t, os.getpid()))
    def sb1(self, t): return self.G[t].r32(V[t]['sb1'])
    def sb2(self, t): return self.G[t].r32(V[t]['sb2'])
    def cb2(self, t): return self.G[t].r32(V[t]['main'] + 4)
    def in_ow(self, t): return self.cb2(t) == V[t]['ow']
    def loc(self):
        r = {}
        for t in self.G:
            d = self.rd(t, self.sb1(t), 8); x, y = struct.unpack_from('<hh', d, 0); r[t] = (d[4], d[5], x, y)
        return r
    def pos(self, t): return struct.unpack('<hh', self.rd(t, V[t]['obj'] + 0x10, 4))
    def setflag(self, f, v=1):
        for t, g in self.G.items():
            a = self.sb1(t) + 0x1270 + f // 8; b = g.r8(a)
            g.w8(a, (b | (1 << (f % 8))) if v else (b & ~(1 << (f % 8)) & 0xFF))
    def getflag(self, t, f):
        return (self.G[t].r8(self.sb1(t) + 0x1270 + f // 8) >> (f % 8)) & 1
    def setvar(self, v, val):
        for t, g in self.G.items(): g.w16(self.sb1(t) + 0x1390 + 2 * (v - 0x4000), val)
    def getvar(self, t, v): return self.G[t].r16(self.sb1(t) + 0x1390 + 2 * (v - 0x4000))
    # ---- run a script: add a sign (bg event) in front of the player and press A
    def script(self, body, press=True):
        """body: bytes of script (without end). executes in each version"""
        for t, g in self.G.items():
            d = romd(t)
            hdr = V[t]['hdr']
            ev = g.r32(hdr + 4)
            evb = bytearray(self.rd(t, ev, 20))
            nobj, nw, nc, nb = evb[0:4]
            ptrs = list(struct.unpack_from('<IIII', evb, 4))
            bgs = bytearray(self.rd(t, ptrs[3], 12 * nb)) if nb else bytearray()
            px, py = self.pos(t)
            fd = g.r8(V[t]['obj'] + 0x18) & 0xF
            occ = {(o['x'], o['y']) for o in objs_live(self, t)}
            DD = {1: (0, 1), 2: (0, -1), 3: (-1, 0), 4: (1, 0)}
            for cand in [fd, 1, 2, 3, 4]:
                if cand in DD and (px - 7 + DD[cand][0], py - 7 + DD[cand][1]) not in occ: break
            if cand != fd:
                b18 = g.r8(V[t]['obj'] + 0x18); g.w8(V[t]['obj'] + 0x18, (b18 & 0xF0) | cand)
            fd = cand
            dx, dy = DD.get(fd, (0, 1))
            sx, sy = px - 7 + dx, py - 7 + dy
            scr = FREE + 0x200
            bgs += struct.pack('<hhBBhI', sx, sy, 0, 0, 0, 0x8000000 | 0) [:0]
            bgs += struct.pack('<hhBBH', sx, sy, 0, 0, 0) + struct.pack('<I', scr)
            for i, b in enumerate(body + b'\x02'): g.w8(scr + i, b)
            for i, b in enumerate(bgs): g.w8(FREE + 0x100 + i, b)
            evb[3] = nb + 1
            ptrs[3] = FREE + 0x100
            struct.pack_into('<IIII', evb, 4, *ptrs)
            for i, b in enumerate(evb): g.w8(FREE + i, b)
            g.w32(hdr + 4, FREE)
        if press:
            for g in self.G.values(): g.press('a', 6, 20)
            self.run(60)
    def warp(self, grp, num, x, y, wait=300, wid=0xFF):
        self.script(bytes([0x39, grp, num, wid]) + struct.pack('<hh', x, y) + b'\x27')
        self.run(wait)
    def additem(self, item, qty=1):
        self.script(b'\x44' + struct.pack('<HH', item, qty)); self.run(30)
        self.keys('B B')
    def close(self):
        for g in self.G.values(): g.close()

ORDER = [[0,0,0,0,0,0,1,1,2,3,2,3,1,1,2,3,2,3,1,1,2,3,2,3],
         [1,1,2,3,2,3,0,0,0,0,0,0,2,3,1,1,3,2,2,3,1,1,3,2],
         [2,3,1,1,3,2,2,3,1,1,3,2,0,0,0,0,0,0,3,2,3,2,1,1],
         [3,2,3,2,1,1,3,2,3,2,1,1,3,2,3,2,1,1,0,0,0,0,0,0]]
TEAM = [
    (150, [540, 396, 58, 105], 0),
    (384, [620, 245, 89, 349], 0),
    (151, [15, 57, 70, 19], 0),
    (249, [249, 127, 148, 291], 0),
    (250, [431, 221, 413, 29], 0),
    (383, [619, 230, 91, 250], 0),
]
def mkmon(M_, t, slot, species, moves, item=0, ability_slot=0, lvl=100, pers=None):
    rom = romd(t)
    base = M_.rd(t, V[t]['party'], 100)
    otid = struct.unpack_from('<I', base, 4)[0]; lang = base[0x12]; otname = base[0x14:0x1B]
    pers = pers if pers is not None else 0x10000 * (slot + 1) * 25
    info = V[t]['si'] + 0x108 * species
    bs = rom[info:info + 6]
    name = rom[info + 44:info + 44 + 13].split(b'\xff')[0][:10]
    sub = [bytearray(12) for _ in range(4)]
    sub[0][0:2] = struct.pack('<H', species & 0x7FF)
    sub[0][2:4] = struct.pack('<H', item)
    sub[0][4:8] = struct.pack('<I', 1250000 if lvl == 100 else lvl ** 3)
    sub[0][8] = 0xFF; sub[0][9] = 255; sub[0][10:12] = struct.pack('<H', 4)
    for i, m in enumerate(moves):
        sub[1][2 * i:2 * i + 2] = struct.pack('<H', m & 0x7FF); sub[1][8 + i] = 40
    sub[2][0:6] = bytes([252] * 6)
    sub[3][2:4] = struct.pack('<H', 100)
    iv = sum(31 << (5 * k) for k in range(6)) | (ability_slot & 1) << 31
    sub[3][4:8] = struct.pack('<I', iv)
    raw = bytearray(48)
    if t == 'e5':
        sub[2] = bytearray(12)
        for k, p in enumerate((0, 1, 3, 2)): raw[12 * p:12 * p + 12] = sub[k]
    else:
      for k in range(4):
        p = ORDER[k][pers % 24]; raw[12 * p:12 * p + 12] = sub[k]
    ck = 0
    for i in range(12):
        v = struct.unpack_from('<I', raw, 4 * i)[0]; ck += v + (v >> 16)
    ck &= 0xFFFF
    key = pers ^ otid
    enc = bytearray(48)
    for i in range(12):
        struct.pack_into('<I', enc, 4 * i, struct.unpack_from('<I', raw, 4 * i)[0] ^ (key if (t != 'e5' or i < 9) else 0))
    m = bytearray(100)
    struct.pack_into('<II', m, 0, pers, otid)
    m[8:18] = (name + b'\xff' * 10)[:10]
    m[0x12] = lang; m[0x13] = 0x02; m[0x14:0x1B] = otname
    struct.pack_into('<HH', m, 0x1C, ck, 0)
    m[0x20:0x50] = enc
    L = lvl
    hp = (2 * bs[0] + 31 + 63) * L // 100 + L + 10
    st = [(2 * b + 31 + 63) * L // 100 + 5 for b in bs[1:6]]
    struct.pack_into('<IBBHHHHHHH', m, 0x50, 0, L, 0xFF, hp, hp, st[0], st[1], st[2], st[3], st[4])
    return bytes(m)
def setteam(M_, team=TEAM):
    for t, g in M_.G.items():
        for slot, (sp, mv, it) in enumerate(team):
            b = mkmon(M_, t, slot, sp, mv, it)
            for i in range(0, 100, 4): g.w32(V[t]['party'] + 100 * slot + i, struct.unpack_from('<I', b, i)[0])
        g.w8(V[t]['count'], len(team))

def sheet(rows, out, cols=2):
    """rows: list of lists of image paths (one per version)"""
    if not rows: return
    nv = len(rows[0])
    W = 242 * nv + 6
    im = Image.new('RGB', (W * cols, 162 * ((len(rows) + cols - 1) // cols)), (70, 70, 70))
    for i, fs in enumerate(rows):
        x, y = (i % cols) * W, (i // cols) * 162
        for k, f in enumerate(fs):
            if f and os.path.exists(f): im.paste(Image.open(f), (x + 242 * k, y))
    im.save(out)
def party_info(M_, t):
    out = []
    g = M_.G[t]
    for s in range(6):
        m = M_.rd(t, V[t]['party'] + 100 * s, 100)
        pers, otid = struct.unpack_from('<II', m, 0)
        if not pers and not otid: break
        key = pers ^ otid
        raw = bytearray(48)
        for i in range(12): struct.pack_into('<I', raw, 4 * i, struct.unpack_from('<I', m, 0x20 + 4 * i)[0] ^ key)
        sub = [raw[12 * ORDER[k][pers % 24]:12 * ORDER[k][pers % 24] + 12] for k in range(4)]
        sp = struct.unpack_from('<H', sub[0], 0)[0] & 0x7FF; it = struct.unpack_from('<H', sub[0], 2)[0]
        out.append((sp, it, m[0x54], struct.unpack_from('<H', m, 0x56)[0]))
    return out

def objs_live(M_, t):
    g = M_.G[t]; d = M_.rd(t, V[t]['obj'], 0x24 * 16); out = []
    for i in range(1, 16):
        o = d[0x24 * i:0x24 * i + 0x24]
        if o[0] & 1:
            x, y = struct.unpack_from('<hh', o, 0x10)
            out.append(dict(i=i, gfx=o[5], lid=o[8], x=x - 7, y=y - 7))
    return out
def map_events(M_, t):
    g = M_.G[t]; ev = g.r32(V[t]['hdr'] + 4)
    e = M_.rd(t, ev, 20); no, nw, nc, nb = e[0:4]; P = struct.unpack_from('<IIII', e, 4)
    objs = []
    od = M_.rd(t, P[0], 24 * no) if no else b''
    for k in range(no):
        o = od[24 * k:24 * k + 24]
        objs.append(dict(lid=o[0], gfx=o[1], x=struct.unpack_from('<h', o, 4)[0], y=struct.unpack_from('<h', o, 6)[0],
                         script=struct.unpack_from('<I', o, 16)[0], flag=struct.unpack_from('<H', o, 20)[0]))
    bd = M_.rd(t, P[3], 12 * nb) if nb else b''
    bgs = [dict(x=struct.unpack_from('<h', bd, 12 * k)[0], y=struct.unpack_from('<h', bd, 12 * k + 2)[0], kind=bd[12 * k + 5],
                arg=struct.unpack_from('<I', bd, 12 * k + 8)[0]) for k in range(nb)]
    wd = M_.rd(t, P[1], 8 * nw) if nw else b''
    warps = [struct.unpack_from('<hhBBBB', wd, 8 * k) for k in range(nw)]
    return dict(objs=objs, bgs=bgs, warps=warps)
def layout(M_, t):
    w, h, p = struct.unpack('<iiI', M_.rd(t, V[t]['lay'], 12))
    m = M_.rd(t, p, w * h * 2)
    return w, h, [struct.unpack_from('<H', m, i * 2)[0] for i in range(w * h)]
def passable(L, x, y):
    w, h, M2 = L; x += 7; y += 7
    return 0 <= x < w and 0 <= y < h and not (M2[y * w + x] & 0x0C00)
def battle_loop(M_, t, name, maxp=300, every=2, onehit=True):
    g = M_.G[t]; fs = []
    base = V[t]['bmons']
    for k in range(maxp):
        for sl in (0, 2):
            b2 = base + 0x8c * sl
            mh = g.r16(b2 + 0x2E)
            if g.r16(b2) and mh and g.r16(b2 + 0x2A) < mh: g.w16(b2 + 0x2A, mh)
        mv = 33 if (k // 12) % 2 == 0 else 247
        for sl in (0, 2):
            b2 = base + 0x8c * sl
            if g.r16(b2) and g.r16(b2 + 0xC) != mv: g.w16(b2 + 0xC, mv)
            if g.r16(b2) and g.r8(b2 + 0x25) < 5: g.w8(b2 + 0x25, 20)
        if onehit:
            for e in (1, 3):
                if g.r16(base + 0x8c * e + 0x2A) > 1: g.w16(base + 0x8c * e + 0x2A, 1)
        g.press('a', 6, 20); g.run(30)
        if k % every == 0:
            f = '%s/%s_%s_%03d.png' % (SH, name, t, k); g.shot(f); fs.append(f)
        if M_.in_ow(t) and k > 3:
            g.run(60)
            if M_.in_ow(t): break
    return fs
def wild(M_, sp, lv, it=0, sp2=0, lv2=0, it2=0):
    M_.script(b'\xb6' + struct.pack('<HBHHBH', sp, lv, it, sp2, lv2, it2) + b'\xb7\x27')
