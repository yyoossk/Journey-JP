"""ジムへ移動して、いちばん奥の人（リーダー）の前まで歩く
python3 gymrun.py group num warpId out.ss"""
import sys, struct, subprocess
P = '/home/claude/Journey-JP/tools_ja/harness/play/'
g_, n_, w_, out = sys.argv[1:5]
subprocess.run(['python3', P + 'warpto.py', '/tmp/s/home7S.ss', out + '.w.ss', g_, n_, w_, 'D16 D16 D16 L16 L16 D40'], check=True)
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g = GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state(out + '.w.ss')
rom = open('/home/claude/Journey-JP/work/journey_jp.gba', 'rb').read()
ev = struct.unpack('<I', g.read(0x2000074, 4))[0] - 0x8000000
op = struct.unpack_from('<I', rom, ev + 4)[0] - 0x8000000
objs = []
for k in range(rom[ev]):
    x, y = struct.unpack_from('<hh', rom, op + 24 * k + 4)
    if struct.unpack_from('<I', rom, op + 24 * k + 16)[0]:
        objs.append(((x + 7, y + 7), k))
print(objs)
(x, y), _ = min(objs, key=lambda t: t[0][1])
r = subprocess.run(['python3', P + 'nav.py', out + '.w.ss', out, '%d,%d' % (x, y + 1), 'noclip'], capture_output=True, text=True)
print(r.stdout.strip())
