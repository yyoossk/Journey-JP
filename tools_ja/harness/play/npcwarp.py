"""マップの人ひとりずつの前へワープして話しかけ、英語版と並べる
python3 npcwarp.py group num 名前
→ /tmp/s/<名前>_<番号>.png"""
import sys, struct, subprocess
P = '/home/claude/Journey-JP/tools_ja/harness/play/'
grp, num, name = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
d = open('/home/claude/Journey-JP/work/journey_jp.gba', 'rb').read()
u = lambda a: struct.unpack_from('<I', d, a)[0]
h = u(u(0x12C6FC4 + 4 * (grp - 37)) - 0x8000000 + 4 * num) - 0x8000000
ev = u(h + 4) - 0x8000000
op = u(ev + 4) - 0x8000000
for k in range(d[ev]):
    t = d[op + 24 * k:op + 24 * k + 24]
    x, y = struct.unpack_from('<hh', t, 4)
    if not struct.unpack_from('<I', t, 16)[0]:
        continue
    st = '/tmp/s/_nw_%s.ss' % name
    subprocess.run(['python3', P + 'teleport.py', st, str(grp), str(num), str(x + 7), str(y + 8)], capture_output=True)
    seq = 'W20 U2 W20 A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . B W30 B W30 B W30'
    subprocess.run(['python3', P + 'cmp.py', st, seq, '%s_%02d' % (name, k)], capture_output=True)
    print(k, (x + 7, y + 7), flush=True)
print('END')
