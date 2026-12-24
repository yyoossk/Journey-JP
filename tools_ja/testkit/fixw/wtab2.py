import sys, struct, json
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness'); sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from gba import GBA
from charmap import enc
rom = sys.argv[1]
d = open(rom, 'rb').read()
g = GBA(rom); g.load_state('/tmp/play104_a/st/d_r25f.jp.ss'); g.run(2)
out = {}
for f in range(17):
    out[f] = [int(g.call(0x082751DD, c, 1, f).split()[0], 16) for c in range(256)]
json.dump(out, open('/tmp/fixw/wtab2.json', 'w'))
ch = enc('あょ 。A1')
for f in out: print(f, [out[f][c] for c in ch])
buf=0x0203F000
for s in ('たおすといちばんたかいのうりょくアップ','あいうえおかきくけこさしすせ'):
    b=enc(s)+b'\xff'
    for i,x in enumerate(b): g.w8(buf+i,x)
    print(s, g.call(0x0827592D, buf, 0xC, 0, 0x90))
g.close()
