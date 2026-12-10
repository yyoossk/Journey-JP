"""Journey のマップの表 → イベント → スクリプトをたどって、使われている文章の場所を集める
（エメラルドから残っているだけの文章と、Journey で本当に出る文章を分けるため）。
スクリプトの中は 1 バイトずつ見て、ROM を指す 4 バイトがあれば、その先が文章なら記録し、
スクリプトの場所（SCRIPT_LO〜SCRIPT_HI）ならさらにたどる。多めに拾うのはかまわない。"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fr_align import maps, is_text, u32, R

from textwriter import SCRIPT_LO, SCRIPT_HI   # v1.0.4 の範囲


def reachable(d):
    seen = set()
    texts = set()
    stack = []

    def push(p):
        if SCRIPT_LO <= p < SCRIPT_HI and p not in seen:
            seen.add(p)
            stack.append(p)

    for h in maps(d):
        ev = u32(d, h + 4) - R
        if not (0 <= ev < len(d) - 20):
            continue
        nobj, nwarp, ncoord, nbg = d[ev], d[ev + 1], d[ev + 2], d[ev + 3]
        lists = [u32(d, ev + 4 + 4 * k) - R for k in range(4)]
        for l, n, size, off in ((lists[0], nobj, 24, 16), (lists[2], ncoord, 16, 12), (lists[3], nbg, 12, 8)):
            if not (0 <= l < len(d)):
                continue
            for k in range(min(n, 64)):
                s = u32(d, l + size * k + off) - R
                push(s)
        ms = u32(d, h + 8) - R
        if 0 <= ms < len(d) - 100:
            for k in range(20):
                if d[ms + 5 * k] == 0:
                    break
                p = u32(d, ms + 5 * k + 1) - R
                if d[ms + 5 * k] in (2, 4) and 0 <= p < len(d):
                    for m in range(30):
                        if u32(d, p + 8 * m) & 0xFFFF == 0:
                            break
                        push(u32(d, p + 8 * m + 4) - R)
                else:
                    push(p)
    while stack:
        a = stack.pop()
        for i in range(0, 300):
            if a + i + 4 > len(d):
                break
            v = u32(d, a + i) - R
            if SCRIPT_LO <= v < 0x2000000:
                if is_text(d, v):
                    texts.add(v)
                else:
                    push(v)
    return texts


if __name__ == '__main__':
    # 環境変数 JOURNEY_SRC で別の版の ROM を指定できる（なしなら roms/journey.gba）
    d = open(os.environ.get('JOURNEY_SRC') or os.path.join(HERE, '..', 'roms', 'journey.gba'), 'rb').read()
    t = reachable(d)
    print(len(t))
