# すべての ポケモン（1〜0x625）× レベル 2〜100 で、つかまえた ときの わざ（GiveBoxMonInitialMoveset）を
# jp と 英語 v1.0.5（e5）で くらべる。ROM の 表から 計算した ものとも くらべる。
#   python3 all_initial.py [ほかの ROM の 名前（jp・e4）]   → NG の 一覧と 数
import sys, struct, time
from multiprocessing import Pool
from lib import *
NUM = 0x625
LEVELS = list(range(2, 101))


def learnset(rom, si, sp):
    p = struct.unpack_from('<I', rom, si + 0x108 * sp + 0x94)[0]
    if not p:
        p = struct.unpack_from('<I', rom, si + 0x94)[0]
    o = p - 0x8000000; out = []
    while True:
        m, l = struct.unpack_from('<HH', rom, o); o += 4
        if m == 0xFFFF: return out
        out.append((m, l))


def expect(ls, lv):
    mv = []
    for m, l in ls:
        if l > lv: break
        if l == 0 or m in mv: continue
        if len(mv) < 4: mv.append(m)
        else: mv = mv[1:] + [m]
    return mv + [0] * (4 - len(mv))


def work(args):
    t, sps = args
    a, b = T(t), T('e5')
    bad = []
    for sp in sps:
        ls = learnset(b.rom, b.v['si'], sp)
        for lv in LEVELS:
            x, y = a.initial(sp, lv), b.initial(sp, lv)
            e = expect(ls, lv)
            if x != y or y != e:
                bad.append((sp, lv, x, y, e))
    a.close(); b.close()
    return bad


if __name__ == '__main__':
    t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
    n = int(os.environ.get('NPROC', '8'))
    sps = list(range(1, NUM + 1))
    chunks = [(t, sps[i::n]) for i in range(n)]
    t0 = time.time()
    with Pool(n) as p:
        bad = sum(p.map(work, chunks), [])
    bad.sort()
    sp_bad = sorted(set(x[0] for x in bad))
    for x in bad[:40]: print('NG', x)
    print('%s: %d しゅるい × %d レベル、ちがう %d（%d しゅるい） %.0f びょう' % (t, len(sps), len(LEVELS), len(bad), len(sp_bad), time.time() - t0))
    print('OK' if not bad else 'NG')
