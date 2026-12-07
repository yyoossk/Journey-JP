# 英語版 FireRed と日本版 FireRed の文章を結ぶ（日本版の公式の文章を使うため）
#   python3 -I tools_ja/fr_align.py → work/fr_us_jp.json（{英語: 日本語}）
# やり方：両方の ROM のマップの表 → イベント → スクリプトを同時にたどる。スクリプトは
# ポインタの値以外は同じなので、同じ位置にあるポインタどうしを組にする。指す先が
# 文章なら訳の組、スクリプトならさらにたどる。
import os, sys, json, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import dec, decj

ROOT = os.path.join(HERE, '..')
R = 0x08000000


def load(name):
    return open(os.path.join(ROOT, 'roms', name), 'rb').read()


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def isp(d, v):
    return R <= v < R + len(d)


def is_header(d, o):
    if o % 4 or o + 0x1C > len(d):
        return False
    return isp(d, u32(d, o)) and isp(d, u32(d, o + 4)) and isp(d, u32(d, o + 8)) and (u32(d, o + 12) == 0 or isp(d, u32(d, o + 12)))


def find_map_groups(d):
    for o in range(0, len(d) - 64, 4):
        v = u32(d, o)
        if not isp(d, v) or (v - R) % 4:
            continue
        k = 0
        while True:
            w = u32(d, o + 4 * k)
            if not isp(d, w) or (w - R) % 4:
                break
            g = w - R
            if not (isp(d, u32(d, g)) and is_header(d, u32(d, g) - R)):
                break
            k += 1
        if k >= 30:
            return o, k
    raise SystemExit('マップの表が見つからない')


def maps(d):
    T, k = find_map_groups(d)
    gs = [u32(d, T + 4 * i) - R for i in range(k)]
    out = []
    for i, g in enumerate(gs):
        j = 0
        while True:
            p = g + 4 * j
            if j and p in gs:
                break
            v = u32(d, p)
            if not isp(d, v) or not is_header(d, v - R):
                break
            out.append(v - R)
            j += 1
    return out


def is_text(d, t):
    e = d.find(b'\xff', t, t + 3000)
    if e < 0 or e - t < 2:
        return False
    s = d[t:e]
    return sum(1 for b in s if 0xBB <= b <= 0xEE or b < 0x60) / len(s) > 0.6


def text_at(d, t):
    return d[t:d.find(b'\xff', t)]


class Aligner:
    def __init__(self, us, jp):
        self.us, self.jp = us, jp
        self.seen = set()
        self.pairs = {}

    def ptr_pair(self, pu, pj):
        u, j = self.us, self.jp
        if (pu, pj) in self.seen:
            return
        self.seen.add((pu, pj))
        tu, tj = pu - R, pj - R
        if is_text(u, tu) and is_text(j, tj):
            self.pairs.setdefault(tu, tj)
        else:
            self.walk(tu, tj)

    def walk(self, a, b, limit=600):
        """スクリプトを並べて読み、同じ位置のポインタを組にする。ちがうバイトが出たらやめる"""
        if ('w', a, b) in self.seen:
            return
        self.seen.add(('w', a, b))
        u, j = self.us, self.jp
        i = 0
        while i < limit and a + i + 4 <= len(u) and b + i + 4 <= len(j):
            vu, vj = u32(u, a + i), u32(j, b + i)
            if isp(u, vu) and isp(j, vj) and (u[a + i] != j[b + i] or vu != vj):
                self.ptr_pair(vu, vj)
                i += 4
                continue
            if u[a + i] != j[b + i]:
                return
            if u[a + i] in (0x02, 0x03) and i > 0 and limit > 64:
                # end / return のあとは別のスクリプト。少しだけ続けて、そこでやめる
                limit = min(limit, i + 1)
            i += 1

    def header(self, hu, hj):
        u, j = self.us, self.jp
        # events
        eu, ej = u32(u, hu + 4) - R, u32(j, hj + 4) - R
        nobj, nwarp, ncoord, nbg = u[eu], u[eu + 1], u[eu + 2], u[eu + 3]
        if (nobj, nwarp, ncoord, nbg) != tuple(j[ej:ej + 4]):
            return False        # 並びがちがうマップは、まちがった組を作らないように使わない
        lists = [(u32(u, eu + 4 + 4 * k) - R, u32(j, ej + 4 + 4 * k) - R) for k in range(4)]
        for (lu, lj), n, size, off in ((lists[0], nobj, 24, 16), (lists[2], ncoord, 16, 12), (lists[3], nbg, 12, 8)):
            for k in range(n):
                su, sj = u32(u, lu + size * k + off), u32(j, lj + size * k + off)
                if isp(u, su) and isp(j, sj):
                    self.walk(su - R, sj - R)
        # map scripts（種類 1 バイト＋ポインタ、0 で終わり）
        mu, mj = u32(u, hu + 8) - R, u32(j, hj + 8) - R
        for k in range(20):
            if u[mu + 5 * k] == 0 or j[mj + 5 * k] == 0:
                break
            pu, pj = u32(u, mu + 5 * k + 1), u32(j, mj + 5 * k + 1)
            if not (isp(u, pu) and isp(j, pj)):
                break
            if u[mu + 5 * k] in (2, 4):     # 条件つきの表（変数 2・値 2・スクリプト 4 の並び）
                tu, tj = pu - R, pj - R
                for m in range(30):
                    if u32(u, tu + 8 * m) & 0xFFFF == 0:
                        break
                    su, sj = u32(u, tu + 8 * m + 4), u32(j, tj + 8 * m + 4)
                    if isp(u, su) and isp(j, sj):
                        self.walk(su - R, sj - R)
            else:
                self.walk(pu - R, pj - R)
        return True


def text_list(d):
    from romscan import find_refs
    return sorted(t for t in find_refs(d) if is_text(d, t))


def fill(us, jp, pairs):
    """組になった文章を目印にして、そのあいだの文章を順番どおりに組にする（数が同じときだけ）"""
    import bisect
    lu, lj = text_list(us), text_list(jp)
    anchors = sorted(pairs.items())
    # 両方で順番が合っている目印だけ使う（いちばん長い増えていく並び）
    best = []
    for u, j in anchors:
        k = bisect.bisect_left([b for a, b in best], j)
        if k == len(best):
            best.append((u, j))
        else:
            best[k] = (u, j)
    chain = []
    last_j = -1
    for u, j in anchors:
        if j > last_j:
            chain.append((u, j))
            last_j = j
    added = 0
    for (u1, j1), (u2, j2) in zip(chain, chain[1:]):
        su = lu[bisect.bisect_right(lu, u1):bisect.bisect_left(lu, u2)]
        sj = lj[bisect.bisect_right(lj, j1):bisect.bisect_left(lj, j2)]
        if su and len(su) == len(sj) and len(su) < 400:
            for a, b in zip(su, sj):
                if a not in pairs:
                    pairs[a] = b
                    added += 1
    print('順番で足した組', added)


def spread(us, jp, al):
    """組になった文章を指しているポインタのまわりを調べて広げる。
    4 バイトそろえの表なら前後の要素どうし、スクリプトならそのあとのポインタどうしを組にする"""
    from romscan import find_refs
    ru, rj = find_refs(us), find_refs(jp)
    done = set()
    for rnd in range(6):
        before = len(al.pairs)
        for tu, tj in list(al.pairs.items()):
            if (tu, tj) in done:
                continue
            done.add((tu, tj))
            pus, pjs = ru.get(tu, []), rj.get(tj, [])
            if len(pus) > 8 or len(pjs) > 8:
                continue
            for pu in pus:
                for pj in pjs:
                    if pu % 4 == 0 and pj % 4 == 0:
                        for step in (4, -4):
                            k = step
                            while abs(k) < 2000:
                                vu, vj = u32(us, pu + k), u32(jp, pj + k)
                                if not (isp(us, vu) and isp(jp, vj)):
                                    break
                                if is_text(us, vu - R) != is_text(jp, vj - R):
                                    break
                                if is_text(us, vu - R):
                                    al.pairs.setdefault(vu - R, vj - R)
                                k += step
                    # スクリプトとして、そのあとを同時に読む
                    al.walk(pu + 4, pj + 4, limit=200)
        print('広げた', rnd, len(al.pairs) - before)
        if len(al.pairs) == before:
            break


def main():
    us, jp = load('fr_us.gba'), load('fr_jp_rev1.gba')
    mu, mj = maps(us), maps(jp)
    print('マップ', len(mu), len(mj))
    al = Aligner(us, jp)
    ng = 0
    for hu, hj in zip(mu, mj):
        if not al.header(hu, hj):
            ng += 1
    fill(us, jp, al.pairs)
    spread(us, jp, al)
    fill(us, jp, al.pairs)
    out = {}
    for tu, tj in al.pairs.items():
        out[dec(text_at(us, tu))] = decj(text_at(jp, tj))
    json.dump(out, open(os.path.join(ROOT, 'work', 'fr_us_jp.json'), 'w'), ensure_ascii=False, indent=0)
    print('組', len(out), '合わないマップ', ng)


if __name__ == '__main__':
    main()
