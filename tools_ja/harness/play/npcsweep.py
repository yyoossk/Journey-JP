"""マップの人に順に話しかけて、英語版と日本語版を並べる
python3 npcsweep.py in.ss 名前 [最大人数]
→ /tmp/s/<名前>_<番号>.png（左が英語、右が日本語）"""
import sys, struct, subprocess
P = '/home/claude/Journey-JP/tools_ja/harness/play/'
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
st, name = sys.argv[1], sys.argv[2]
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 12
g = GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state(st)
od = g.read(0x2003278, 0x24 * 16)
w, h, p = struct.unpack('<iiI', g.read(0x3003dd0, 12))
m = g.read(p, w * h * 2)
ok = lambda x, y: 0 <= x < w and 0 <= y < h and not struct.unpack_from('<H', m, (y * w + x) * 2)[0] & 0xC00
rom = open('/home/claude/Journey-JP/work/journey_jp.gba', 'rb').read()
ev = struct.unpack('<I', g.read(0x2000074, 4))[0] - 0x8000000
op = struct.unpack_from('<I', rom, ev + 4)[0] - 0x8000000
objs = []
for k in range(rom[ev]):
    x, y = struct.unpack_from('<hh', rom, op + 24 * k + 4)
    sc = struct.unpack_from('<I', rom, op + 24 * k + 16)[0]
    if sc:
        objs.append((x + 7, y + 7))
g.close() if hasattr(g, 'close') else None
print(len(objs), objs)
for i, (x, y) in enumerate(objs[:mx]):
    for dx, dy, face in ((0, 1, 'U'), (0, -1, 'D'), (1, 0, 'L'), (-1, 0, 'R')):
        if ok(x + dx, y + dy):
            r = subprocess.run(['python3', P + 'nav.py', st, '/tmp/s/_np_%s.ss' % name, '%d,%d' % (x + dx, y + dy)], capture_output=True, text=True)
            if 'GOAL' in r.stdout:
                break
    else:
        continue
    if 'GOAL' not in r.stdout:
        print(i, 'とどかない', x, y)
        continue
    seq = '%s2 W20 A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . B W30 B W30 B W30' % face
    subprocess.run(['python3', P + 'cmp.py', '/tmp/s/_np_%s.ss' % name, seq, '%s_%02d' % (name, i)], capture_output=True)
    print(i, (x, y), 'done')
