# ふたご 3 組の 文を ぜんぶ（はじめ・まけ・2ひき いない・再戦）スクリプトの msgbox で 出して 画面で 確かめる
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f import *
rom = romd('jp')
want = {0x1B6: (37, 12, 10, 10), 0x1B9: (37, 12, 10, 10), 0x1C9: (37, 12, 10, 10)}   # 文だけ見るので 1のしまの 町で（トレーナーの 目に 入らない所）
P = {}
for i in range(len(rom) - 40):
    if rom[i] == 0x5C and rom[i + 2] == 0:
        tid = struct.unpack_from('<H', rom, i + 3)[0]
        if tid in want:
            for k in range(9):
                v = struct.unpack_from('<I', rom, i + 5 + 4 * k)[0]
                if 0x08000000 <= v < 0x0A000000 and rom[(v & 0x1FFFFFF)] not in (0x5C,):
                    t = rom[v & 0x1FFFFFF: (v & 0x1FFFFFF) + 3]
                    P.setdefault(tid, [])
                    if v not in P[tid]: P[tid].append(v)
                elif v == 0 or k > 6: continue
                else: break
for tid, ptrs in P.items():
    grp, num, x, y = want[tid]
    m = M('home', ('jp',), 'tw%x' % tid)
    m.warp(grp, num, x, y, wait=200); m.keys('B B')
    for v in [v for v in ptrs if not (v & 0x1FFFFFF) in (0x40C253, 0x40C297, 0x419A48, 0x419A81)]:
        m.script(b'\x0f\x00' + struct.pack('<I', v) + b'\x09\x04', press=True)
        m.run(60); m.shot()
        for k in range(4):
            m.keys('A'); m.shot()
            if m.in_ow('jp'): pass
        m.keys('B B')
    m.flush('e2_tw%x' % tid, cols=4); m.close(); print(hex(tid), len(ptrs), [hex(v) for v in ptrs], flush=True)
