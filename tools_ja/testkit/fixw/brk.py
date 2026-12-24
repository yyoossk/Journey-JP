import sys
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness'); sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from gba import GBA
from charmap import enc, decj
rom = sys.argv[1]; s = sys.argv[2]; W = int(sys.argv[3]) if len(sys.argv)>3 else 196
g = GBA(rom); g.load_state('/tmp/play104_a/st/d_r25f.jp.ss'); g.run(5)
buf = 0x0203F000
b = enc(s) + b'\xff'
for i, x in enumerate(b): g.w8(buf + i, x)
print(g.call(0x0819D0D1, buf))
print(g.call(0x0819D3C9, buf, W, 2, 0, 0))
out = g.read(buf, 200); out = out[:out.index(0xff)]
print(decj(out))
g.close()
