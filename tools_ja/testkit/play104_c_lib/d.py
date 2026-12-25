import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, os
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image, ImageChops
EN = f'{JJP_ROOT}/roms/journey_v104.gba'
JP = f'{JJP_SCR}/jp104_a.gba'
EVP = 0x200529c; SBP = 0x30054dc
OUT = f'{JJP_SCR}/play104_c/shots'
M = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
B = {'A': 'a', 'B': 'b', 'S': 'start', 'Lb': 'l', 'Rb': 'r', 'Se': 'select'}

class Dual:
    def __init__(self, sav=None, state=None, tag='x'):
        self.tag = tag
        self.G = []
        for i, rom in enumerate((EN, JP)):
            s = None
            if sav:
                s = f'{JJP_SCR}/play104_c/sav/_%s_%d_%d.sav' % (tag, os.getpid(), i)
                open(s, 'wb').write(open(sav, 'rb').read())
            self.G.append(GBA(rom, sav=s))
        if state:
            self.load(state)
        self.n = 0
    def load(self, st):
        self.G[0].load_state(st + '.en.ss'); self.G[1].load_state(st + '.jp.ss')
    def save(self, st):
        self.G[0].save_state(st + '.en.ss'); self.G[1].save_state(st + '.jp.ss')
    def each(self, f):
        return [f(g) for g in self.G]
    def run(self, n): self.each(lambda g: g.run(n))
    def press(self, k, on=6, off=20): self.each(lambda g: g.press(k, on, off))
    def hold(self, k, n):
        for g in self.G:
            g.hold(k); g.run(n); g.hold('none'); g.run(10)
    def seq(self, s, shoot=False, name=None):
        out = []
        for t in s.split():
            if t == '.':
                out.append(self.shot(name)); continue
            k, n = (t[:2], t[2:]) if t[:2] in B else (t[0], t[1:])
            n = int(n or (1 if k in B else 16))
            if k in M: self.hold(M[k], n)
            elif k == 'W': self.run(n)
            else:
                for _ in range(n):
                    self.press(B[k]); self.run(30)
            if shoot: out.append(self.shot(name))
        return out
    def shot(self, name=None):
        name = name or self.tag
        self.n += 1
        fs = []
        for i, g in enumerate(self.G):
            f = '%s/%s_%03d_%s.png' % (OUT, name, self.n, 'en' if i == 0 else 'jp')
            g.shot(f); fs.append(f)
        return fs
    def r32(self, a): return [g.r32(a) for g in self.G]
    def loc(self):
        r = []
        for g in self.G:
            sb = g.r32(SBP)
            d = g.read(sb, 8, tmp=f'{JJP_SCR}/play104_c/_d%d_%d.bin' % (os.getpid(), id(g)))
            x, y = struct.unpack_from('<hh', d, 0)
            r.append((d[4], d[5], x, y))
        return r
    def close(self): self.each(lambda g: g.close())

def sheet(pairs, out, cols=2):
    im = Image.new('RGB', (488 * cols, 164 * ((len(pairs) + cols - 1) // cols)), (60, 60, 60))
    for i, (a, b) in enumerate(pairs):
        x, y = (i % cols) * 488, (i // cols) * 164
        im.paste(Image.open(a), (x, y)); im.paste(Image.open(b), (x + 242, y))
    im.save(out)
