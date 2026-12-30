# じっさいの ゲームで：コリンク Lv3（たいあたり・にらみつける）に バッグの ふしぎなアメを つかって Lv4 に する。
# old（v1.0.2）・jp・英語 v1.0.5（e5）で、でんきショック（84）を おぼえるかと 画面を くらべる（ステート ng5）。
# キーは kit_a の mk_learn.sh（pyn0）と おなじ（てもちの 2 ばんめに つかう）→ work/scratch/learnset/candy.png
#   python3 t_candy.py [種族 レベル]
import struct, sys, os
from fd import F, need, JJP_SCR
import lib
KEYS = 'S W40 D W20 D W20 A W90 R W30 R W30 R W30 R W30 A W30 A W60 D W30 A W90 . A W60 . A W60 . A W60 . A W60 .'


def setlv(m, t, slot, sp, lv):
    g = m.G[t]
    a = F.V[t]['party'] + 100 * slot
    mm = g.read(a, 100)
    raw, o = lib.dec(mm, t)
    gg = lib.sub(raw, o, 'G')
    e = struct.unpack_from('<I', raw, gg + 4)[0]
    rate = F.romd(t)[F.V[t]['si'] + 0x108 * sp + 0x15]
    struct.pack_into('<I', raw, gg + 4, (e & ~0x1FFFFF) | lib.exp_for(rate, lv))
    mm = bytearray(lib.enc(mm, raw, t)); mm[0x54] = lv
    for i in range(0, 100, 4): g.w32(a + i, struct.unpack_from('<I', mm, i)[0])


def moves(m, t, slot):
    g = m.G[t]; a = F.V[t]['party'] + 100 * slot
    if t == 'e5':
        return [int(g.call(0x82108DD, a, 0x14 + i, 0).split()[0], 16) for i in range(4)]
    raw, o = lib.dec(g.read(a, 100), t)
    return list(struct.unpack_from('<4H', raw, lib.sub(raw, o, 'A')))


def main():
    sp, lv = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (403, 3)
    need('ng5')
    m = F.M('ng5', ('old', 'jp', 'e5'), 'candy')
    m.run(20)
    F.setteam(m, [(19, [33, 39, 98, 1], 0), (sp, [33, 43, 0, 0], 0)])
    for t in m.G:
        setlv(m, t, 0, 19, 6)
        setlv(m, t, 1, sp, lv)
    m.additem(102, 5)
    before = {t: moves(m, t, 1) for t in m.G}
    m.keys(KEYS, 'candy')
    after = {t: moves(m, t, 1) for t in m.G}
    lvs = {t: m.G[t].read(F.V[t]['party'] + 100, 100)[0x54] for t in m.G}
    for t in m.G:
        print('%-4s Lv%d → Lv%d  わざ %s → %s' % (t, lv, lvs[t], before[t], after[t]))
    m.flush('../candy', 3)
    ok = lvs['jp'] == lv + 1 and after['jp'] == after['e5'] and 84 in after['jp']
    print('OK' if ok else 'NG', JJP_SCR + '/learnset/candy.png')
    m.close()


if __name__ == '__main__':
    main()
