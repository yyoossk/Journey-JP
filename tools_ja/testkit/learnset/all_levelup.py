# レベルアップで おぼえる わざ（MonTryLearningNewMoveAtLevel）と、進化したときに おぼえる わざ
# （MonTryLearningNewMoveEvolution：レベル 0 と 今の レベルの わざ）を、すべての ポケモンで jp と e5 で くらべる。
#   レベルアップ：表の レベル L ごとに、L-1 で つかまえた わざで L に あがった とき おぼえる わざと 最後の わざ
#   進化：レベル 2・16・36・60 で つかまえた わざで 進化の わざを 呼んだ とき
#   python3 all_levelup.py [jp|e4]
import sys, time
from multiprocessing import Pool
from lib import *
from all_initial import learnset, NUM
FN = {'jp': (0x81EE209, 0x81EDFE5), 'old': (0x81EE209, 0x81EDFE5), 'e4': (0x81EE209, 0x81EDFE5), 'e5': (0x82111F1, 0x821CE9D)}


def r0(g, *a):
    return int(g.call(*a).split()[0], 16) & 0xFFFF


def levelup(x, sp, lv):
    at, _ = FN[x.t]
    x.initial(sp, lv - 1)
    addr = x.setmon_keep(sp, lv)
    got, first = [], 1
    for _ in range(12):
        r = r0(x.g, at, addr, first, lv); first = 0
        if r == 0: break
        got.append(r)
    return got, x.moves()


def evo(x, sp, lv):
    _, ev = FN[x.t]
    x.initial(sp, lv)
    addr = x.v['party']
    got, first = [], 1
    for _ in range(12):
        r = r0(x.g, ev, addr, first); first = 0
        if r == 0: break
        got.append(r)
    return got, x.moves()


def work(args):
    t, sps = args
    a, b = T(t), T('e5')
    bad = []; n = 0
    for sp in sps:
        ls = learnset(b.rom, b.v['si'], sp)
        for lv in sorted(set(l for m, l in ls if 2 <= l <= 100)):
            x, y = levelup(a, sp, lv), levelup(b, sp, lv); n += 1
            if x != y: bad.append(('lv', sp, lv, x, y))
        for lv in (2, 16, 36, 60):
            x, y = evo(a, sp, lv), evo(b, sp, lv); n += 1
            if x != y: bad.append(('evo', sp, lv, x, y))
    a.close(); b.close()
    return bad, n


if __name__ == '__main__':
    t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
    n = int(os.environ.get('NPROC', '2'))
    sps = list(range(1, NUM + 1))
    t0 = time.time()
    with Pool(n) as p:
        rs = p.map(work, [(t, sps[i::n]) for i in range(n)])
    bad = sorted(sum((r[0] for r in rs), []), key=lambda z: (z[0], z[1], z[2])); cnt = sum(r[1] for r in rs)
    for z in bad[:30]: print('NG', z)
    print('%s: %d ためし、ちがう %d（%d しゅるい） %.0f びょう' % (t, cnt, len(bad), len(set(z[1] for z in bad)), time.time() - t0))
    print('OK' if not bad else 'NG')
