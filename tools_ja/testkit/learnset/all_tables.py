# わざの表を とりだす 関数（レベル・わざマシンなど・タマゴわざ）が かえす 表を、すべての ポケモンで
# jp と e5 で くらべる。jp の CanLearnTeachableMove・SpeciesHasEggMove も 表の わざ すべてで 1 を かえすか 見る
#   python3 all_tables.py [jp|e4]
import sys, struct
from lib import *
from all_initial import NUM
GET = {'jp': dict(lv=0x81ECD11, teach=0x81ECD4D, egg=0x81ECD89), 'e5': dict(teach=0x8211BAD, egg=0x8211BF9)}
GET['e4'] = GET['old'] = GET['jp']
CAN = dict(teach=0x81ED9A1, egg=0x81ED945)


def u16list(rom, p, step=2):
    o = p - 0x8000000; out = []
    if not 0 <= o < len(rom): return None
    while True:
        m = struct.unpack_from('<H', rom, o)[0]
        if m == 0xFFFF: return out
        out.append(m if step == 2 else (m, struct.unpack_from('<H', rom, o + 2)[0])); o += step


def main():
    t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
    a, b = T(t), T('e5')
    bad = 0; can_bad = 0; nmove = 0; kinds = {}
    for sp in range(0, NUM + 1):
        for k in ('lv', 'teach', 'egg'):
            pa = int(a.g.call(GET[t][k], sp).split()[0], 16)
            if k == 'lv':
                pb = struct.unpack_from('<I', b.rom, b.v['si'] + 0x108 * sp + 0x94)[0] or \
                    struct.unpack_from('<I', b.rom, b.v['si'] + 0x94)[0]
            else:
                pb = int(b.g.call(GET['e5'][k], sp).split()[0], 16)
            la = u16list(a.rom, pa, 4 if k == 'lv' else 2)
            lb = u16list(b.rom, pb, 4 if k == 'lv' else 2)
            if la != lb:
                bad += 1; kinds[k] = kinds.get(k, 0) + 1
                if bad <= 20: print('NG', sp, k, len(la), len(lb))
            if k != 'lv' and sp and t == 'jp':
                for m in lb:
                    nmove += 1
                    if int(a.g.call(CAN[k], sp, m).split()[0], 16) != 1:
                        can_bad += 1
                        if can_bad <= 20: print('NG can', sp, k, m)
    print('しゅるい別', kinds)
    print('%s: 表の ちがい %d、CanLearn・HasEggMove が 0 %d / %d' % (t, bad, can_bad, nmove))
    print('OK' if not bad and not can_bad else 'NG')


if __name__ == '__main__':
    main()
