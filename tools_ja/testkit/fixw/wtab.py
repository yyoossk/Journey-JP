import sys, struct, json
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom = sys.argv[1]
d = open(rom, 'rb').read()
g = GBA(rom); g.load_state('/tmp/play104_a/st/d_r25f.jp.ss'); g.run(2)
out = {}
for i in range(16):
    fid, fn = struct.unpack_from('<II', d, 0xFB5034 + 8 * i)
    if fid in (0, 1, 2, 7, 8):
        out[fid] = [int(g.call(fn, c, 0).split()[0], 16) for c in range(256)]
json.dump(out, open('/tmp/fixw/wtab.json', 'w'))
print({k: v[:16] for k, v in out.items()})
g.close()
