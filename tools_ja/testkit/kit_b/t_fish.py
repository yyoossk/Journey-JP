# つりざおで かかるか：マップに 入って StartFishing(さお)（0x816F4B8）を 呼び、つりの タスク（Task_Fishing 0x816F2A5）の
# tStep（data[0]）を 見る。0xB・0xC＝かかった（6・7 は 同じ フレームで すぐ すすむ ので 見えない）、0xD〜0xF・0x11・0x12＝はずれ（…つれない）。乱数（0x3006EB8）を かえて 何回も
#   python3 t_fish.py ROMの印(kb|jb) さお(0=ボロ 1=いい 2=すごい) 回数 ミニゲーム(1=あり 0=なし) [ステート]（ふつう sf3＝サファリゾーン 35-63。つれる ポケモンが いる）
#   せってい「つりゲーム」は 変数 0x40FC の 下 2 ビット（1＝なし「つれた ポケモンと すぐ たたかう」）。0x8180544 が 見る
from f import *
import random
t = sys.argv[1]; rod = int(sys.argv[2]); N = int(sys.argv[3]); mg = int(sys.argv[4])
state = sys.argv[5] if len(sys.argv) > 5 else 'sf3'
m = M(state, (t,), 'fish%s%d' % (t, rod))
m.run(30)
m.setvar(0x40FC, (m.getvar(t, 0x40FC) & ~3) | (0 if mg else 1))
st = '%s/_fish_%s_%d.ss' % (SS, t, os.getpid())
g = m.G[t]; g.save_state(st)
TASKS, FN = 0x3006F78, 0x0816F2A5
STUB = 0x0203FF00
sb1 = m.sb1(t)
print('0x40FB=%X 0x40FC=%X' % (m.getvar(t, 0x40FB), m.getvar(t, 0x40FC)), m.loc())
random.seed(rod * 7 + 1)
res = collections.Counter(); seqs = collections.Counter()
for k in range(N):
    g.load_state(st)
    for i in range(4): g.w32(0x3006EB8 + 4 * i, random.getrandbits(32))
    # StartFishing(さお) を よぶ 小さな プログラムを RAM に 置いて、看板の スクリプトの callnative で 呼ぶ
    stub = struct.pack('<HHHHI', 0x2000 | rod, 0x4B01, 0x4718, 0x46C0, 0x0816F4B9)   # movs r0,#rod ; ldr r3,[pc,#4] ; bx r3 ; nop ; .word
    for i, b in enumerate(stub): g.w8(STUB + i, b)
    m.script(b'\x23' + struct.pack('<I', STUB | 1), press=False)
    g.press('a', 6, 20); g.run(20)
    seq = []; out = None
    ti = [i for i in range(16) if g.r32(TASKS + 40 * i) == FN and g.r8(TASKS + 40 * i + 4)]
    if not ti: res['タスクなし'] += 1; continue
    a = TASKS + 40 * ti[0]
    for f_ in range(800):
        g.run(2)
        if g.r32(a) != FN or not g.r8(a + 4): out = 'おわった'; break
        step = g.r16(a + 8)
        if not seq or seq[-1] != step: seq.append(step)
        if step in (0xB, 0xC): out = 'かかった'; break
        if step in (0xD, 0xE, 0xF, 0x11, 0x12): out = 'はずれ'; break
    res[out] += 1; seqs[tuple(seq)] += 1
    if k == 0: g.shot('%s/fish_%s_%d.png' % (SH, t, rod))
print(t, 'さお', rod, 'ミニゲーム', mg, dict(res), dict(seqs))
os.remove(st)
