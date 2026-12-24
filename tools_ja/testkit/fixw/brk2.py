import sys
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness'); sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from gba import GBA
from charmap import enc, decj
rom = sys.argv[1]
g = GBA(rom); g.load_state('/tmp/play104_a/st/d_r25f.jp.ss'); g.run(5)
buf = 0x0203F000
def brk(s, W=196, L=2, tog=1):
    b = enc(s) + b'\xff'
    for i, x in enumerate(b): g.w8(buf + i, x)
    sp = int(g.cmd('reg', 13), 16); g.w32(sp, tog)
    g.call(0x0819D0D1, buf)
    g.call(0x0819D759, buf, W, L, 0)
    out = g.read(buf, 300); return decj(out[:out.index(0xff)])
if __name__ == '__main__':
    print(brk(sys.argv[2]))
