# gbah を Python から動かすための小さな入れ物
#   from gba import GBA
#   g = GBA('roms/journey.gba'); g.run(300); g.press('START'); g.shot('a.png')
# 複数の GBA を同時に作れば並列でテストできる（1つずつ別のプロセス）
import os, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _mkdir(path):
    """書きこむ 先の フォルダが なければ 作る（work/scratch の 下は 作業ごとに ちがうので）"""
    d = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)


class GBA:
    def __init__(self, rom, sav=None, exe=os.path.join(HERE, 'gbah')):
        if not os.path.exists(rom):
            raise FileNotFoundError('ROM が ない: %s（くらべる 用の *_base.gba は sh tools_ja/testkit/mkbase.sh で、'
                                    'ほかは tools_ja/testkit/README.md を 見る）' % rom)
        if not os.path.exists(exe):
            raise FileNotFoundError('%s が ない（sh tools_ja/setup.sh か sh tools_ja/harness/build.sh で 組む）' % exe)
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        if sav:
            _mkdir(sav)
            self.cmd('sav', sav)
        self.cmd('rom', rom)

    def cmd(self, *a):
        self.p.stdin.write(' '.join(str(x) for x in a) + '\n')
        self.p.stdin.flush()
        r = self.p.stdout.readline().strip()
        if not r.startswith('OK'):
            raise RuntimeError('%s -> %s' % (a, r))
        return r[3:]

    def run(self, n=1): return int(self.cmd('run', n))
    def hold(self, k='none'): self.cmd('hold', k)
    def press(self, k, on=4, off=12): return self.cmd('press', k, on, off)
    def shot(self, path): _mkdir(path); self.cmd('shot', path)
    def r8(self, a): return int(self.cmd('r8', '%X' % a), 16)
    def r16(self, a): return int(self.cmd('r16', '%X' % a), 16)
    def r32(self, a): return int(self.cmd('r32', '%X' % a), 16)
    def w8(self, a, v): self.cmd('w8', '%X' % a, '%X' % v)
    def w16(self, a, v): self.cmd('w16', '%X' % a, '%X' % v)
    def w32(self, a, v): self.cmd('w32', '%X' % a, '%X' % v)
    def save_state(self, path): _mkdir(path); self.cmd('ss', path)
    def load_state(self, path): self.cmd('ls', path)
    def call(self, fn, *args):
        r = self.cmd('call', '%X' % fn, *['%X' % a for a in args])
        return r
    def bp(self, at, n, path): return int(self.cmd('bp', '%X' % at, n, path))
    def watch(self, lo, hi): self.cmd('watch', '%X' % lo, '%X' % hi)
    def wlog(self, path): self.cmd('wlog', path)
    def rwatch(self, path): return int(self.cmd('rwatch', path))
    def rlog(self, path): return int(self.cmd('rlog', path))
    def pc(self): return int(self.cmd('reg', 15), 16)

    def read(self, a, n, tmp=None):
        # 一時ファイルはプロセスごとに分ける（何本も同時に動かすと中身が入れかわるため）
        tmp = tmp or os.path.join(tempfile.gettempdir(), '_gbadump_%d_%d.bin' % (os.getpid(), id(self)))
        self.cmd('dump', '%X' % a, '%X' % n, tmp)
        return open(tmp, 'rb').read()

    def close(self):
        try:
            self.p.stdin.write('quit\n'); self.p.stdin.flush(); self.p.wait(5)
        except Exception:
            self.p.kill()
