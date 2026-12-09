"""ジムへ移動して、いちばん奥の人（リーダー）の前まで歩く
python3 gymrun.py group num warpId out.ss"""
import sys, struct, subprocess
P = '/home/claude/Journey-JP/tools_ja/harness/play/'
g_, n_, w_, out = sys.argv[1:5]
subprocess.run(['python3', P + 'warpto.py', '/tmp/s/home7S.ss', '/tmp/s/_gw.ss', g_, n_, w_, 'D16 D16 D16 L16 L16 D40'], check=True)
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g = GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state('/tmp/s/_gw.ss')
od = g.read(0x2003278, 0x24 * 16)
objs = [(struct.unpack_from('<hh', od, o + 0x10), od[o + 8]) for o in range(0, len(od), 0x24) if od[o] & 1 and od[o + 8] not in (0xff, 0xfe)]
print(objs)
(x, y), _ = min(objs, key=lambda t: t[0][1])
r = subprocess.run(['python3', P + 'nav.py', '/tmp/s/_gw.ss', out, '%d,%d' % (x, y + 1)], capture_output=True, text=True)
print(r.stdout.strip())
