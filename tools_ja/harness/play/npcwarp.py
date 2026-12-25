"""マップの人ひとりずつの前へワープして話しかけ、英語版と並べる
python3 npcwarp.py group num 名前
→ work/scratch/s/<名前>_<番号>.png"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, subprocess
P = f'{JJP_ROOT}/tools_ja/harness/play/'
grp, num, name = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
d = open(f'{JJP_ROOT}/work/journey_jp.gba', 'rb').read()
u = lambda a: struct.unpack_from('<I', d, a)[0]
h = u(u(0x12C6FC4 + 4 * (grp - 37)) - 0x8000000 + 4 * num) - 0x8000000
ev = u(h + 4) - 0x8000000
op = u(ev + 4) - 0x8000000
for k in range(d[ev]):
    t = d[op + 24 * k:op + 24 * k + 24]
    x, y = struct.unpack_from('<hh', t, 4)
    if not struct.unpack_from('<I', t, 16)[0]:
        continue
    st = f'{JJP_SCR}/s/_nw_%s.ss' % name
    subprocess.run(['python3', P + 'teleport.py', st, str(grp), str(num), str(x + 7), str(y + 8)], capture_output=True)
    seq = 'W20 U2 W20 A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . B W30 B W30 B W30'
    subprocess.run(['python3', P + 'cmp.py', st, seq, '%s_%02d' % (name, k)], capture_output=True)
    print(k, (x + 7, y + 7), flush=True)
print('END')
